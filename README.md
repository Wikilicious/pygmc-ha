# PyGMC for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories)
[![Validate](https://github.com/Wikilicious/pygmc-ha/actions/workflows/validate.yml/badge.svg)](https://github.com/Wikilicious/pygmc-ha/actions/workflows/validate.yml)
[![Test](https://github.com/Wikilicious/pygmc-ha/actions/workflows/test.yml/badge.svg)](https://github.com/Wikilicious/pygmc-ha/actions/workflows/test.yml)

PyGMC brings your Geiger counter into Home Assistant. Plug the counter in over USB and PyGMC reads counts per minute and the dose rate, entirely locally. PyGMC is built on the [pygmc](https://github.com/Wikilicious/pygmc) library, from the same author.

## Supported devices

PyGMC works with every counter the pygmc library supports, currently these GQ Electronics models:

| Series | Models |
|---|---|
| GMC-300 | GMC-300, GMC-300S, GMC-300E+ |
| GMC-320 | GMC-320, GMC-320S, GMC-320+, GMC-320+V5 |
| GMC-500 | GMC-500, GMC-500+ |
| GMC-600 | GMC-600, GMC-600+ |
| GMC-800 | GMC-800 |
| GMC-SE | GMC-SE |

If PyGMC does not recognize a counter, setup stops and shows the version the counter reports. [Open a pygmc issue](https://github.com/Wikilicious/pygmc/issues) with that version to get it supported.

## Sensors

Each counter becomes one device with the sensors its model supports:

| Sensor | Unit | Models | Enabled by default |
|---|---|---|---|
| Counts per minute | CPM | All | Yes |
| Dose rate | μSv/h | All | Yes |
| Battery voltage (diagnostic) | V | 300, 320, 500, 600 series, SE | Yes |
| Temperature (diagnostic) | °C | 300, 320 series, SE | No |

- **Dose rate** is calculated from counts per minute with the calibration points stored in your counter.
- **Temperature** is disabled by default because the sensor needs a few readings to settle.
- **Disabled sensors** can be enabled from the entity settings.

## Installation

Home Assistant 2026.5 or newer is required.

[![Open your Home Assistant instance and open this repository in the Marketplace or HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Wikilicious&repository=pygmc-ha&category=integration)

### Marketplace (Home Assistant 2026.11 and newer)

1. Go to **Settings** > **Marketplace** and search for **PyGMC Geiger Counter**. If it is not listed yet, select **Add from link** and enter `Wikilicious/pygmc-ha`.
2. Open it and select **Install**.

### HACS (Home Assistant 2026.5 to 2026.10)

1. In HACS, search for **PyGMC Geiger Counter**. If it is not listed yet, open the menu, select **Custom repositories** and add `https://github.com/Wikilicious/pygmc-ha` with the type **Integration**.
2. Download it and restart Home Assistant.

### Manual

Copy `custom_components/pygmc` from the [latest release](https://github.com/Wikilicious/pygmc-ha/releases/latest) into the `custom_components` folder of your Home Assistant configuration, then restart Home Assistant.

## Setup

Plug the counter into the machine running Home Assistant and switch it on. Then:

- **If PyGMC Geiger Counter appears under Discovered** in **Settings** > **Devices & services**, select **Add**, then **Submit**. PyGMC sends nothing to the port before you select Submit, since other devices, such as Arduino boards, can use the same USB chip as the counter.
- **Otherwise**, go to **Settings** > **Devices & services** > **Add integration** > **PyGMC Geiger Counter**.

The only setting is the **Serial port**. Ports with the counter's USB chip are listed first, under **Recommended for PyGMC Geiger Counter**. To type a path instead, select **Enter manually**, and prefer a `/dev/serial/by-id/...` path over `/dev/ttyUSB0`, which can change when devices are plugged in a different order. PyGMC detects the model and baud rate on its own.

To move the counter to another port later, select **Reconfigure** on its entry. If PyGMC finds a configured counter on a new port during setup or discovery, it updates that counter's entry instead of adding a duplicate.

### Giving Home Assistant access to the counter

| Installation | What to do |
|---|---|
| Home Assistant OS, Supervised | Nothing; USB serial ports are available automatically. |
| Container | Pass the port into the container, for example `--device /dev/serial/by-id/usb-1a86_USB2.0-Serial-if00-port0`, or with `devices:` in Docker Compose. |
| Core | Add the user running Home Assistant to the `dialout` group, for example `sudo usermod -aG dialout homeassistant`, then restart Home Assistant. |
| Virtual machine | Pass the USB device through to the VM, for example in Proxmox under **Hardware** > **Add** > **USB Device**. |

## Data updates

PyGMC polls the counter every 30 seconds, and every sensor records long-term statistics.

The interval is fixed on purpose. PyGMC follows Home Assistant's [integration quality scale](https://contributors.home-assistant.io/core/quality-scale/), see [quality_scale.yaml](custom_components/pygmc/quality_scale.yaml). Its [polling rule](https://contributors.home-assistant.io/core/quality-scale/appropriate-polling/) leaves the interval to the integration, not the user, and points anyone who needs a different rate to an automation.

**Tip: poll faster.** Home Assistant has a [built-in way](https://www.home-assistant.io/common-tasks/general/#defining-a-custom-polling-interval) to set your own interval:

1. On the entry's menu, select **System options** and turn off **Enable polling for changes**.
2. Add an automation that refreshes one of the counter's sensors. All of its sensors update together.

```yaml
automation:
  - alias: Poll the Geiger counter every 5 seconds
    triggers:
      - trigger: time_pattern
        seconds: /5
    actions:
      - action: homeassistant.update_entity
        target:
          entity_id: sensor.gmc_320_counts_per_minute
```

## Examples

Notify when radiation stays above a threshold. The typical background level is around 0.1 μSv/h, depending on location:

```yaml
automation:
  - alias: Radiation above normal
    triggers:
      - trigger: numeric_state
        entity_id: sensor.gmc_320_dose_rate
        above: 0.5
        for:
          minutes: 5
    actions:
      - action: notify.notify
        data:
          title: Radiation alert
          message: >-
            The dose rate has been {{ states('sensor.gmc_320_dose_rate') }} μSv/h
            for 5 minutes.
```

Other ideas:

- Show the dose rate history on a dashboard with a **Statistics graph** card, using the mean of each day.
- Warn before the battery of a portable counter runs out, using **Battery voltage**.

## Known limitations

- **One program per port.** While PyGMC has the counter open, other programs, such as GQ Data Viewer and pygmc scripts, cannot use it, and the other way around.
- **Several CH340 adapters share one by-id path.** GQ counters use the CH340 USB chip, which has no USB serial number. Two of these adapters, for example a counter and another device, compete for the same `/dev/serial/by-id/` link. PyGMC checks the counter's serial number on every connection and raises a repair issue if a different counter answers. Use a `/dev/serial/by-path/` path in that case.
- **Counter settings are read at connection time.** After changing the calibration on the counter, reload the entry so the dose rate uses the new points.
- **Not exposed:** history logs stored on the counter, the separate high and low dose tubes of the GMC-500+, and the Wi-Fi and GMCmap upload settings of the 500 and 600 series.

## Troubleshooting

When the counter cannot be read, its sensors become unavailable and the log says why. Problems you need to fix also appear under **Settings** > **Repairs**.

| Message | What to do |
|---|---|
| Serial port does not exist | Check the cable and that the counter is switched on. On Container and VM installations, pass the port through as described above. If the port vanishes moments after plugging the counter into an Ubuntu host, the brltty package has mistaken its adapter for a braille display: remove it with `sudo apt remove brltty`, or comment out its `1a86/7523` rule in `/usr/lib/udev/rules.d/85-brltty.rules`, then plug the counter in again. |
| Home Assistant is not allowed to open the port | On Core installations, add the Home Assistant user to the `dialout` group as described above. |
| No answer from the counter | Check that the counter is on and that no other program is using the port. |
| A different counter answers | Plug in the right counter, or select **Reconfigure** on the entry and choose the counter's new port. |

PyGMC keeps retrying and recovers by itself once the problem is fixed; repairs then clear themselves.

When reporting a problem, include:

- **Debug logs.** On the entry's menu, select **Enable debug logging**, reproduce the problem, then disable it to download the log.
- **Diagnostics.** On the entry's menu, select **Download diagnostics**. The file contains the counter's model, firmware and calibration, and redacts its serial number.

## Removal

1. Go to **Settings** > **Devices & services**, select **PyGMC Geiger Counter**, and on the entry's menu select **Delete**.
2. If you installed with the Marketplace or HACS, uninstall **PyGMC Geiger Counter** there and restart Home Assistant.

## Development

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync --group dev   # Python 3.14 virtual environment with Home Assistant and the test harness
uv run pytest         # tests, with 100% coverage required
uv run ruff check && uv run ruff format --check
uv run mypy           # strict type checking
scripts/develop       # Home Assistant at http://localhost:8123 with PyGMC loaded
```

- **Tests need no hardware.** `tests/fake_gmc.py` emulates counters at the serial level, so pygmc's discovery, model detection and calibration code runs unmodified.
- **CI also tests the oldest supported Home Assistant release**, matching `homeassistant` in `hacs.json`.
- **On WSL2**, attach the counter to Linux with [usbipd-win](https://github.com/dorssel/usbipd-win) to try it with `scripts/develop`.

To release, publish a GitHub release with a tag like `v1.2.0`. A workflow sets that version in the manifest and attaches the `pygmc.zip` that the Marketplace and HACS install.

## License

[MIT](LICENSE)
