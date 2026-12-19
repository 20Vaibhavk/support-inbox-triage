"""Load and validate the client data exactly as the client sent it."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class Message:
    id: str
    received: str
    subject: str
    body: str

    @property
    def text(self) -> str:
        return f"{self.subject}\n{self.body}"


@dataclass(frozen=True)
class Ticket:
    ticket: str
    product: str
    status: str
    visit_date: Optional[str]
    slot: Optional[str]


@dataclass(frozen=True)
class Dataset:
    brief: dict
    messages: list
    tickets: list


def load(path: str | Path) -> Dataset:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("client_brief", "inbox", "open_tickets_export"):
        if key not in raw:
            raise ValueError(f"dataset is missing {key!r}; refusing to guess a shape")
    messages = [
        Message(id=m["id"], received=m["received"], subject=m["subject"], body=m["body"])
        for m in raw["inbox"]
    ]
    tickets = [
        Ticket(
            ticket=t["ticket"],
            product=t["product"],
            status=t["status"],
            visit_date=t.get("visit_date"),
            slot=t.get("slot"),
        )
        for t in raw["open_tickets_export"]["tickets"]
    ]
    if not messages:
        raise ValueError("inbox is empty")
    return Dataset(brief=raw["client_brief"], messages=messages, tickets=tickets)
