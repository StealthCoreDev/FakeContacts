"""Shared application settings and constants."""
from __future__ import annotations

import logging
import os

APP = "FakeContacts"
VERSION = "5.2"
MAX_CLI = 100_000
MAX_WEB = 10_000
MAX_BOT = 2_000
DEFAULT_OUT = os.path.join(os.getcwd(), "output")
HTTP_TIMEOUT = 30
TRANSIENT_HTTP = frozenset({429, 500, 502, 503, 504})

FORMATS = ("vcf", "txt", "csv", "json")
MIME_TYPES = {
    "txt": "text/plain; charset=utf-8",
    "vcf": "text/vcard; charset=utf-8",
    "csv": "text/csv; charset=utf-8",
    "json": "application/json; charset=utf-8",
}

LOG_FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
log = logging.getLogger("fakecontacts")
