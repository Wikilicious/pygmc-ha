"""Constants for the PyGMC integration."""

from datetime import timedelta
import logging
from typing import Final

DOMAIN: Final = "pygmc"
LOGGER = logging.getLogger(__package__)

MANUFACTURER: Final = "GQ Electronics"

CONF_BAUDRATE: Final = "baudrate"

# Fixed on purpose: HA's quality scale (appropriate-polling) has the integration pick
# the interval, not the user. Want it faster? An automation, see README > Data updates.
SCAN_INTERVAL: Final = timedelta(seconds=30)

# CH340 USB-to-serial chip inside GMC counters - same defaults pygmc uses in
# get_gmc_usb_devices(). It's a generic chip... plenty of other hardware uses it.
# A vid/pid match alone never proves a GMC is plugged in.
GMC_USB_VID: Final = 0x1A86
GMC_USB_PID: Final = 0x7523

TROUBLESHOOTING_URL: Final = "https://github.com/Wikilicious/pygmc-ha#troubleshooting"
