"""Constants used by Speedtest NG."""

from typing import Final

DOMAIN: Final = "speedtest_ng"

CONF_SERVER_NAME: Final = "server_name"
CONF_SERVER_ID: Final = "server_id"

ATTR_BYTES_RECEIVED: Final = "bytes_received"
ATTR_BYTES_SENT: Final = "bytes_sent"
ATTR_DISTANCE: Final = "distance_km"
ATTR_JITTER: Final = "jitter"
ATTR_LATITUDE: Final = "latitude"
ATTR_LONGITUDE: Final = "longitude"
ATTR_SERVER_COUNTRY: Final = "server_country"
ATTR_SERVER_ID: Final = "server_id"
ATTR_SERVER_NAME: Final = "server_name"
ATTR_SERVER_SPONSOR: Final = "server_sponsor"

DEFAULT_NAME: Final = "SpeedTest NG"
DEFAULT_SERVER: Final = "*Auto Detect"

ATTRIBUTION: Final = "Data retrieved from Speedtest.net by Ookla"
