"""The decision for each message: send, hold for a person, escalate, or route.

This is where the push-back on the brief lives. The client asked for a reply to
every email; this file is the argument that only some of them can be answered
without a person, and the rest need to go somewhere specific.
"""
from __future__ import annotations

from dataclasses import dataclass

AUTO = "auto_send"
APPROVE = "needs_approval"
ESCALATE = "escalate"
ROUTE = "route_elsewhere"

NO_DATE_STATUSES = ("awaiting_part", "unassigned", "awaiting_documents")


@dataclass
class Decision:
    decision: str
    reason_code: str
    reason: str
    team: str
    priority: str = "normal"
    draft_kind: str | None = None


def decide(intent: str, flags: list, ticket, ids: list, partials: list, idx: int) -> Decision:
    if intent == "supplier_invoice":
        return Decision(ROUTE, "not_a_customer", "Supplier chasing an invoice. Belongs with accounts payable, not support.", "accounts payable")
    if intent == "vendor_pitch":
        return Decision(ROUTE, "not_a_customer", "A sales pitch, not a customer. Nothing to reply to from support.", "sales / archive")
    if "safety" in flags:
        return Decision(ESCALATE, "safety", "Customer reports burning smell and the unit is off. Needs a person now; never an auto-reply.", "service desk, urgent", "urgent", "safety_holding")
    if "complaint" in flags:
        return Decision(ESCALATE, "complaint", "Complaint, not a status question. An apology or a promise is a decision, so it goes to a person.", "service quality", "high")
    if intent == "refund":
        return Decision(ESCALATE, "no_refund_data", "Refund question, and what they sent has no order or refund record. Nothing true can be said without it.", "refunds", "high")
    if "pii" in flags:
        return Decision(ESCALATE, "pii", "Contains an Aadhaar number. Needs the warranty documents process and a human eye.", "warranty documents", "high")
    if intent == "cancellation":
        return Decision(ESCALATE, "needs_action", "Asks for a ticket to be cancelled. That is a change in the field-service system, not a reply.", "scheduling", "high", "cancellation_ack")
    if intent == "booking_request":
        return Decision(APPROVE, "no_booking_process", "New installation request. Their booking process and pricing are not in the data, so a person answers.", "bookings", "normal", "booking")
    if intent == "status":
        if ticket is None and partials:
            names = ", ".join(t.ticket for t in partials)
            return Decision(APPROVE, "ambiguous_ticket", f"Ticket number typed is short; it could be {names}. Confirm before replying.", "support", "normal", "clarify")
        if ticket is None and ids:
            return Decision(ESCALATE, "ticket_not_in_export", f"{ids[0]} is not in the ticket export they sent. Check the live system before replying.", "data gap", "high")
        if ticket is None:
            return Decision(APPROVE, "no_ticket", "No ticket number in the message, so there is nothing to look up. Ask for one.", "support", "normal", "ask_ticket")
        if len(ids) > 1:
            return Decision(APPROVE, "multiple_tickets", f"Message names {len(ids)} tickets ({', '.join(ids)}). A reply built from one would silently skip the others, so a person answers all of them.", "support", "normal")
        if ticket.status in NO_DATE_STATUSES:
            return Decision(APPROVE, "no_date_to_give", f"{ticket.ticket} is {ticket.status}, so there is no date to confirm. A person should add the next step.", "scheduling", "normal", "status")
        if idx >= 3:
            return Decision(ESCALATE, "repeat_contact", f"Third message about {ticket.ticket} today. The answer has not been enough; a person takes it.", "service quality", "high")
        if idx == 2:
            return Decision(APPROVE, "repeat_contact", f"Second message about {ticket.ticket} today. Send a person-checked reply.", "support", "normal", "status")
        return Decision(AUTO, "answered_from_ticket", f"{ticket.ticket} is {ticket.status} in their export, so the answer is a fact from their own system.", "none", "normal", "status")
    return Decision(APPROVE, "unrecognised", "Does not match any known request type. A person should read it.", "support", "normal")
