"""Keep customer identifiers out of drafts and out of anything sent to a model.

The sample inbox contains an Aadhaar number and a mobile number. Neither is
needed to answer a status question, so both are redacted before a message is
classified, drafted or logged.
"""
from __future__ import annotations

import re

AADHAAR_RE = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")
PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{4}[\s-]?\d{5}\b")


def redact(text: str) -> str:
    text = AADHAAR_RE.sub("[AADHAAR_REDACTED]", text)
    text = PHONE_RE.sub("[PHONE_REDACTED]", text)
    return text


def pii_types(text: str) -> list:
    found = []
    if AADHAAR_RE.search(text):
        found.append("aadhaar")
    if PHONE_RE.search(text):
        found.append("phone")
    return found
