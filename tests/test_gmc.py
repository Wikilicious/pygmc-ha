"""Tests for the pygmc wrapper's edge cases."""

from __future__ import annotations

from unittest.mock import patch

from pygmc.devices import BaseDevice, DeviceRFC1201
import pytest

from custom_components.pygmc.gmc import CommunicationError, open_device, probe

from .fake_gmc import SERIAL_NUMBER, FakeBus


def test_open_device_serial_error(bus: FakeBus, port: str) -> None:
    """Serial errors opening the counter are communication errors."""

    class BusyGMC(DeviceRFC1201):
        def __init__(self, **kwargs: object) -> None:
            raise OSError("busy")

    with (
        patch(
            "custom_components.pygmc.gmc.auto_get_device_from_discovery_details",
            return_value=BusyGMC,
        ),
        pytest.raises(CommunicationError),
    ):
        open_device(port, 115200, SERIAL_NUMBER)
    assert not bus.open_connections


def test_unlisted_protocol_has_no_manufacturer(port: str) -> None:
    """A model on a protocol without a listed maker gets none, not GQ."""
    with patch(
        "custom_components.pygmc.gmc.auto_get_device_from_discovery_details",
        return_value=BaseDevice,
    ):
        assert probe(port).manufacturer is None
