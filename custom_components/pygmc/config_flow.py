"""Config flow for PyGMC."""

from __future__ import annotations

import os
from typing import Any, override

import voluptuous as vol

from homeassistant.components import usb
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PORT
from homeassistant.helpers.selector import SerialPortSelector
from homeassistant.helpers.service_info.usb import UsbServiceInfo

from .const import CONF_BAUDRATE, DOMAIN, LOGGER
from .gmc import GMCError, GMCIdentity, NoResponseError, UnsupportedModelError, probe

# HA's own port picker: ports matching the manifest's usb matcher are listed first,
# under "Recommended for ...", and nothing is picked for the user. With a plain
# dropdown the frontend fills in the first port... right after a Marketplace install
# that was a Zooz Z-Wave stick, one Submit away from being probed with GMC commands.
PORT_SCHEMA = vol.Schema({vol.Required(CONF_PORT): SerialPortSelector()})


def _ports_match(port: str, others: set[str]) -> bool:
    # realpath - /dev/serial/by-id/... and /dev/ttyUSB0 can be the same port
    return os.path.realpath(port) in {os.path.realpath(other) for other in others}


class PortInUseError(GMCError):
    """Another entry already uses the port."""

    translation_key = "port_in_use"


class PyGMCConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for PyGMC."""

    VERSION = 1
    MINOR_VERSION = 1

    _discovered_port: str

    @override
    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Let the user pick the counter's serial port."""
        errors: dict[str, str] = {}
        placeholders: dict[str, str] = {}
        if user_input is not None:
            try:
                identity = await self._async_probe(user_input[CONF_PORT])
            except GMCError as err:
                errors["base"] = err.translation_key
                placeholders = err.translation_placeholders
            except Exception:
                # Unsure of every exception pygmc/pyserial can throw. Log it, tell the
                # user to check the logs, don't crash the flow.
                LOGGER.exception("Unexpected error probing %s", user_input[CONF_PORT])
                errors["base"] = "unknown"
            else:
                return await self._async_create_entry(identity)

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(PORT_SCHEMA, user_input),
            errors=errors,
            description_placeholders=placeholders,
        )

    @override
    async def async_step_usb(self, discovery_info: UsbServiceInfo) -> ConfigFlowResult:
        """
        Handle a plugged in USB serial adapter of the kind GMC counters use.

        Nothing is written to the port until the user confirms. The CH340 chip is
        generic... the thing behind it may not be a GMC at all. Sending it GMC
        commands uninvited is rude (and who knows what it does to an Arduino).
        """
        port = await self.hass.async_add_executor_job(
            usb.get_serial_by_id, discovery_info.device
        )
        if await self.hass.async_add_executor_job(
            _ports_match, port, self._configured_ports()
        ):
            return self.async_abort(reason="already_configured")
        # Only the port is known until the counter is probed - no serial number yet.
        # Side effect: if the user ignores this discovery, later discoveries on the
        # same port are ignored too.
        await self.async_set_unique_id(
            f"{discovery_info.vid}:{discovery_info.pid}_{port}"
        )
        self._abort_if_unique_id_configured()
        self._discovered_port = port
        self.context["title_placeholders"] = {"port": port}
        return await self.async_step_usb_confirm()

    async def async_step_usb_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Probe the discovered port once the user agrees."""
        errors: dict[str, str] = {}
        placeholders = {"port": self._discovered_port}
        if user_input is not None:
            try:
                identity = await self._async_probe(self._discovered_port)
            except NoResponseError:
                # Not a GMC. Some other CH340 gadget.
                return self.async_abort(
                    reason="not_gmc_device", description_placeholders=placeholders
                )
            except UnsupportedModelError as err:
                return self.async_abort(
                    reason="unsupported_model",
                    description_placeholders=err.translation_placeholders,
                )
            except GMCError as err:
                errors["base"] = err.translation_key
                placeholders = err.translation_placeholders
            except Exception:
                LOGGER.exception("Unexpected error probing %s", self._discovered_port)
                errors["base"] = "unknown"
            else:
                return await self._async_create_entry(identity)

        self._set_confirm_only()
        return self.async_show_form(
            step_id="usb_confirm",
            errors=errors,
            description_placeholders=placeholders,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Let the user move the counter to another serial port."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        placeholders: dict[str, str] = {}
        if user_input is not None:
            try:
                # Known baudrate first. If the user picked the port the running entry
                # is on, cycling through every baudrate would mess with its line
                # settings.
                identity = await self._async_probe(
                    user_input[CONF_PORT],
                    entry.data[CONF_BAUDRATE],
                    exclude_entry_id=entry.entry_id,
                )
            except GMCError as err:
                errors["base"] = err.translation_key
                placeholders = err.translation_placeholders
            except Exception:
                LOGGER.exception("Unexpected error probing %s", user_input[CONF_PORT])
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(identity.serial_number)
                self._abort_if_unique_id_mismatch(reason="wrong_device")
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates={
                        CONF_PORT: identity.port,
                        CONF_BAUDRATE: identity.baudrate,
                    },
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                PORT_SCHEMA, user_input or {CONF_PORT: entry.data[CONF_PORT]}
            ),
            errors=errors,
            description_placeholders=placeholders,
        )

    async def _async_probe(
        self,
        port: str,
        baudrate: int | None = None,
        exclude_entry_id: str | None = None,
    ) -> GMCIdentity:
        # strip() - a copy-pasted path with a trailing space is not a missing port
        port = port.strip()
        # Another entry already talks to this port. pygmc doesn't lock ports, so a
        # second entry - or this very probe - would talk over it.
        if await self.hass.async_add_executor_job(
            _ports_match, port, self._configured_ports(exclude_entry_id)
        ):
            raise PortInUseError(port)
        return await self.hass.async_add_executor_job(probe, port, baudrate)

    async def _async_create_entry(self, identity: GMCIdentity) -> ConfigFlowResult:
        await self.async_set_unique_id(identity.serial_number)
        # Already configured counter showed up on another port? Follow it there.
        self._abort_if_unique_id_configured(
            updates={CONF_PORT: identity.port, CONF_BAUDRATE: identity.baudrate}
        )
        return self.async_create_entry(
            title=identity.model,
            data={CONF_PORT: identity.port, CONF_BAUDRATE: identity.baudrate},
        )

    def _configured_ports(self, exclude_entry_id: str | None = None) -> set[str]:
        return {
            entry.data[CONF_PORT]
            for entry in self._async_current_entries(include_ignore=False)
            if entry.entry_id != exclude_entry_id
        }
