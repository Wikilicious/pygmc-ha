"""Constants for the PyGMC integration."""

from datetime import timedelta
import logging
from typing import Final

DOMAIN: Final = "pygmc"
LOGGER = logging.getLogger(__package__)

CONF_BAUDRATE: Final = "baudrate"

# Fixed on purpose: HA's quality scale (appropriate-polling) has the integration pick
# the interval, not the user. Want it faster? An automation, see README > Data updates.
SCAN_INTERVAL: Final = timedelta(seconds=30)

TROUBLESHOOTING_URL: Final = "https://github.com/Wikilicious/pygmc-ha#troubleshooting"
