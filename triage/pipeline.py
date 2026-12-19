"""Run every message through the same four steps and keep the reasoning."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Optional

from . import classify, decide, draft, grounding, pii, tickets
from .dataset import Dataset


@dataclass
class Record:
    id: str
    received: str
    subject: str
    intent: str
    language: str
    flags: list = field(default_factory=list)
    ticket_id: Optional[str] = None
    ticket_status: Optional[str] = None
    ticket_product: Optional[str] = None
    contact_index: int = 1
    decision: str = ""
    reason_code: str = ""
    reason: str = ""
    team: str = ""
    priority: str = "normal"
    draft: Optional[str] = None
    draft_status: Optional[str] = None
    grounded: Optional[bool] = None

    def to_dict(self) -> dict:
        return asdict(self)


def analyse(ds: Dataset) -> list:
    records = []
    for m in ds.messages:
        clean = pii.redact(m.text)
        intent = classify.intent(clean)
        flags = classify.flags(m.text)
        lang = classify.language(m.text)
        ids = tickets.ticket_ids(clean)
        ticket = tickets.find(ds.tickets, ids[0]) if ids else None
        partials = tickets.partial_candidates(ds.tickets, ids[0]) if ids and not ticket else []
        key = ticket.ticket if ticket else (ids[0] if ids else None)
        idx = classify.contact_index(ds.messages, m, key)
        d = decide.decide(intent, flags, ticket, ids, partials, idx)

        text = None
        allowed = None
        if d.draft_kind == "status":
            text, allowed = draft.status_reply(ticket, lang, idx)
        elif d.draft_kind == "clarify":
            text, allowed = draft.clarify_reply(ids[0], [t.ticket for t in partials], lang)
        elif d.draft_kind == "ask_ticket":
            text, allowed = draft.ask_for_ticket_reply(lang)
        elif d.draft_kind == "booking":
            text, allowed = draft.booking_reply()
        elif d.draft_kind == "cancellation_ack":
            text, allowed = draft.cancellation_ack(ticket)
        elif d.draft_kind == "safety_holding":
            text, allowed = draft.safety_holding_reply()

        grounded = None
        if text is not None:
            grounding.check(text, allowed)
            grounded = True

        records.append(
            Record(
                id=m.id,
                received=m.received,
                subject=pii.redact(m.subject),
                intent=intent,
                language=lang,
                flags=flags,
                ticket_id=ticket.ticket if ticket else (ids[0] if ids else None),
                ticket_status=ticket.status if ticket else None,
                ticket_product=ticket.product if ticket else None,
                contact_index=idx,
                decision=d.decision,
                reason_code=d.reason_code,
                reason=d.reason,
                team=d.team,
                priority=d.priority,
                draft=text,
                draft_status=(d.decision if text else None),
                grounded=grounded,
            )
        )
    return records
