"""A draft is only allowed to state facts that are in the record.

Every date, time, ticket number and product name in a draft is checked against
the ticket it came from. If a draft invents one, this raises instead of sending.
That is the single check I would least want to be without, so it is also the
first test.
"""
from __future__ import annotations

import re

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

DATE_RE = re.compile(r"\b(\d{1,2})\s+(" + "|".join(MONTHS) + r")\b")
TIME_RE = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s?(am|pm)\b", re.IGNORECASE)
TICKET_RE = re.compile(r"\bSR-\d{4,5}\b")
ORDER_RE = re.compile(r"\bKH-\d{4,5}\b")


class NotGrounded(Exception):
    pass


def facts_in(text: str) -> dict:
    return {
        "tickets": set(TICKET_RE.findall(text)),
        "orders": set(ORDER_RE.findall(text)),
        "dates": {f"{d} {m}" for d, m in DATE_RE.findall(text)},
        "times": {f"{h} {ap.lower()}" for h, _, ap in TIME_RE.findall(text)},
    }


def check(text: str, allowed: dict, product: str | None = None) -> None:
    """Raise NotGrounded if the text claims anything outside `allowed`."""
    found = facts_in(text)
    problems = []
    for key in ("tickets", "orders", "dates", "times"):
        extra = found[key] - set(allowed.get(key, ()))
        if extra:
            problems.append(f"{key} not in the record: {sorted(extra)}")
    if product and product.lower() not in text.lower():
        problems.append(f"product name missing: expected {product!r}")
    if problems:
        raise NotGrounded("; ".join(problems))
