"""Draft replies. Short, factual, and never a promise the data cannot support.

No relative words ("today", "tomorrow"): a draft approved on Monday morning
must still be true if it goes out on Tuesday.
"""
from __future__ import annotations

from datetime import date

from .grounding import MONTHS

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
SIGN = "Kelvin Home Appliances support"


def fmt_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{WEEKDAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]}"


def fmt_date_hi(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} ({WEEKDAYS[d.weekday()]})"


def _hour(hh: str) -> str:
    h = int(hh.split(":")[0])
    return f"{h % 12 or 12} {'am' if h < 12 else 'pm'}"


def fmt_slot(slot: str) -> tuple:
    start, end = slot.split("-")
    return _hour(start), _hour(end)


STATUS_EN = {
    "scheduled": "Ticket {ticket} ({product}) is booked for {date}, between {start} and {end}.",
    "closed": "Ticket {ticket} ({product}) was closed after the visit on {date}, between {start} and {end}.",
    "awaiting_part": "Ticket {ticket} ({product}) is waiting on a part, so there is no visit date yet.",
    "unassigned": "Ticket {ticket} ({product}) has not been assigned to a technician yet, so there is no visit date yet.",
    "awaiting_documents": "Ticket {ticket} ({product}) is waiting on documents before it can be scheduled, so there is no visit date yet.",
}

STATUS_HI = {
    "scheduled": "Ticket {ticket} ({product}) {date} ko {start} se {end} ke beech scheduled hai.",
    "closed": "Ticket {ticket} ({product}) ka visit {date} ko {start} se {end} ke beech hua tha aur ab ye closed hai.",
    "awaiting_part": "Ticket {ticket} ({product}) ek part ka wait kar raha hai, isliye visit ki date abhi tay nahi hai.",
    "unassigned": "Ticket {ticket} ({product}) abhi kisi technician ko assign nahi hua hai, isliye visit ki date abhi tay nahi hai.",
    "awaiting_documents": "Ticket {ticket} ({product}) ke documents ka intezaar hai, uske baad hi visit tay hogi.",
}


def _status_facts(ticket) -> dict:
    facts = {"tickets": [ticket.ticket], "orders": [], "dates": [], "times": []}
    if ticket.visit_date:
        facts["dates"].append(fmt_date(ticket.visit_date).split(" ", 1)[1])
    if ticket.slot:
        start, end = fmt_slot(ticket.slot)
        facts["times"] = [start, end]
    return facts


def status_reply(ticket, lang: str = "en", repeat: int = 1) -> tuple:
    table = STATUS_HI if lang.startswith("hi") else STATUS_EN
    hindi = lang.startswith("hi")
    start = end = ""
    if ticket.slot:
        start, end = fmt_slot(ticket.slot)
    if hindi:
        when = fmt_date_hi(ticket.visit_date) if ticket.visit_date else ""
    else:
        when = fmt_date(ticket.visit_date) if ticket.visit_date else ""
    body = table[ticket.status].format(
        ticket=ticket.ticket,
        product=ticket.product,
        date=when,
        start=start,
        end=end,
    )
    if repeat >= 2:
        # Counting the customer's own emails is a fact from the inbox, and it is
        # the one thing a second copy of the same answer can honestly add.
        n = "second" if repeat == 2 else f"{repeat}th"
        body = f"We can see this is your {n} email about {ticket.ticket} today. " + body
    hello = "Namaste," if hindi else "Hello,"
    text = f"{hello}\n\n{body}\n\nThanks,\n{SIGN}"
    return text, _status_facts(ticket)


def clarify_reply(given: str, candidates: list, lang: str = "en") -> tuple:
    if len(candidates) == 1:
        body = (
            f"The number in your email, {given}, is one digit short of a ticket in our system. "
            f"Did you mean {candidates[0]}? If so, reply and we will check it for you."
        )
    else:
        listed = " or ".join(candidates)
        body = (
            f"The number in your email, {given}, matches more than one ticket in our system: {listed}. "
            "Could you send the full number so we check the right one?"
        )
    text = f"Hello,\n\n{body}\n\nThanks,\n{SIGN}"
    # `given` is quoted back from the customer's own email, so it is a fact from
    # the inbox even though it is not a ticket in the export.
    return text, {"tickets": list(candidates) + [given], "orders": [], "dates": [], "times": []}


def ask_for_ticket_reply(lang: str = "en") -> tuple:
    body = (
        "Thanks for writing. We could not find a ticket number in your email. "
        "Could you send it (it starts with SR-) so we can look into it?"
    )
    text = f"Hello,\n\n{body}\n\nThanks,\n{SIGN}"
    return text, {"tickets": [], "orders": [], "dates": [], "times": []}


def booking_reply() -> tuple:
    body = (
        "Thanks for writing about the installation. To book it we need three things: "
        "the model, the invoice or order number, and the installation address with pincode. "
        "Send those and we will take it from there."
    )
    text = f"Hello,\n\n{body}\n\nThanks,\n{SIGN}"
    return text, {"tickets": [], "orders": [], "dates": [], "times": []}


def cancellation_ack(ticket) -> tuple:
    body = (
        f"We have your request to cancel {ticket.ticket} ({ticket.product}). "
        "Our scheduling team will confirm the cancellation on this email."
    )
    text = f"Hello,\n\n{body}\n\nThanks,\n{SIGN}"
    return text, {"tickets": [ticket.ticket], "orders": [], "dates": [], "times": []}


def safety_holding_reply() -> tuple:
    body = (
        "Please stop using the appliance and keep it unplugged. "
        "We are treating this as urgent and someone from our service team will contact you."
    )
    text = f"Hello,\n\n{body}\n\nThanks,\n{SIGN}"
    return text, {"tickets": [], "orders": [], "dates": [], "times": []}
