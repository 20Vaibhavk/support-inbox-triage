"""Ticket and order numbers: exact matches only, plus a partial-match helper.

The point of this module is what it refuses to do. If a message names a ticket
the export does not contain, or half a ticket number, we say so instead of
picking the nearest one.
"""
from __future__ import annotations

import re
from typing import Iterable, Optional

TICKET_RE = re.compile(r"\bSR[\s-]?(\d{4,5})\b", re.IGNORECASE)
ORDER_RE = re.compile(r"\bKH[\s-]?(\d{4,5})\b", re.IGNORECASE)


def ticket_ids(text: str) -> list:
    seen = []
    for digits in TICKET_RE.findall(text):
        tid = f"SR-{digits}"
        if tid not in seen:
            seen.append(tid)
    return seen


def order_ids(text: str) -> list:
    seen = []
    for digits in ORDER_RE.findall(text):
        oid = f"KH-{digits}"
        if oid not in seen:
            seen.append(oid)
    return seen


def find(tickets: Iterable, ticket_id: str) -> Optional[object]:
    for t in tickets:
        if t.ticket.upper() == ticket_id.upper():
            return t
    return None


def partial_candidates(tickets: Iterable, ticket_id: str) -> list:
    """Tickets whose number starts with the digits the customer typed.

    'SR-4011' is short by one digit; this returns every ticket it could be.
    It never resolves the ambiguity itself.
    """
    digits = re.sub(r"\D", "", ticket_id)
    if len(digits) < 4:
        return []
    return [t for t in tickets if t.ticket.split("-")[1].startswith(digits)]
