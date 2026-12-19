"""What kind of message is this, and does it carry risk?

Deliberately rule-based and boring. The failure this has to avoid is a wrong
auto-reply, and rules are the only thing I can read line by line with the
client's team and say "this is every case that sends mail by itself".
"""
from __future__ import annotations

import re

from . import pii, tickets

# Order matters: the first intent that matches wins. Safety and complaints sit
# above status because they also mention tickets and technicians.
INTENTS = [
    "safety",
    "complaint",
    "refund",
    "supplier_invoice",
    "vendor_pitch",
    "cancellation",
    "booking_request",
    "warranty_documents",
    "status",
    "other",
]

KEYWORDS = {
    "safety": ["burning", "smoke", "spark", "electric shock", "catch fire", "melted", "unplugged"],
    "complaint": [
        "consumer forum",
        "rude",
        "disappointed",
        "third visit",
        "still leaking",
        "not fixed",
        "extra in cash",
        "asked for rs",
        "asked for \u20b9",
        "unacceptable",
    ],
    "refund": ["refund", "money back", "returned the"],
    "supplier_invoice": ["payment reminder", "overdue", "kindly arrange payment", "spares"],
    "vendor_pitch": ["partnership", "15 minutes", "platform used by", "cut your ticket volume"],
    "cancellation": ["cancel my", "please cancel"],
    "booking_request": ["want to book", "book installation", "how do i do that"],
    "warranty_documents": ["warranty claim", "attaching my"],
    "status": ["status", "when", "scheduled", "confirm the date", "technician", "visit", "kab", "aayega", "hoga"],
}

HINGLISH = ["kab", "aayega", "batao", "hoga", "bhaiya", "nahi", "kar rahe"]


def intent(text: str) -> str:
    low = text.lower()
    for name in INTENTS:
        for kw in KEYWORDS.get(name, []):
            if kw in low:
                return name
    return "other"


def language(text: str) -> str:
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    low = text.lower()
    if sum(1 for w in HINGLISH if w in low) >= 2:
        return "hi-en"
    return "en"


def flags(text: str) -> list:
    """Risk flags, independent of intent."""
    low = text.lower()
    out = []
    for name in ("safety", "complaint"):
        if any(kw in low for kw in KEYWORDS[name]):
            out.append(name)
    if "consumer forum" in low or "legal" in low:
        out.append("legal_threat")
    if pii.pii_types(text):
        out.append("pii")
    if tickets.order_ids(text) and "refund" not in low:
        out.append("order_reference")
    return out


def contact_index(messages: list, current, ticket_id: str | None) -> int:
    """1 for the first message about a ticket that day, 2 for the next, and so on.

    A third message about the same ticket is the clearest signal in this inbox
    that something is already going wrong, so the decision layer uses it.
    """
    if not ticket_id:
        return 1
    n = 0
    for m in messages:
        if ticket_id in tickets.ticket_ids(m.text):
            n += 1
        if m.id == current.id:
            return n
    return n
