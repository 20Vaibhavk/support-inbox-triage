"""The checks I would least want to be without.

Run: python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from triage import dataset, grounding, pii, pipeline, tickets

DATA = Path(__file__).resolve().parents[1] / "data" / "client-inbox.json"
DS = dataset.load(DATA)
RECORDS = pipeline.analyse(DS)
BY_ID = {r.id: r for r in RECORDS}


class TestEveryMessageIsHandled(unittest.TestCase):
    def test_one_record_per_message(self):
        self.assertEqual(len(RECORDS), 24)
        self.assertEqual({r.id for r in RECORDS}, {m.id for m in DS.messages})

    def test_every_record_has_a_decision_and_a_reason(self):
        allowed = {"auto_send", "needs_approval", "escalate", "route_elsewhere"}
        for r in RECORDS:
            self.assertIn(r.decision, allowed, r.id)
            self.assertTrue(r.reason.strip(), r.id)
            self.assertTrue(r.team.strip(), r.id)


class TestDraftsAreGrounded(unittest.TestCase):
    """No draft may name a ticket, date or time that is not in the client's data."""

    def test_every_draft_cites_only_real_tickets_and_their_dates(self):
        known = {t.ticket for t in DS.tickets}
        typed = {m.id: set(tickets.ticket_ids(m.text)) for m in DS.messages}
        for r in RECORDS:
            if not r.draft:
                continue
            found = grounding.facts_in(r.draft)
            for tid in found["tickets"]:
                # A draft may quote a number the customer typed, even a wrong one,
                # but it may never cite a ticket the client's export does not have.
                self.assertTrue(
                    tid in known or tid in typed[r.id],
                    f"{r.id} invented ticket {tid}",
                )
            if not found["tickets"]:
                continue
            cited = [t for t in DS.tickets if t.ticket in found["tickets"]]
            for date_str in found["dates"]:
                expected = {
                    f"{int(t.visit_date[8:10])} {grounding.MONTHS[int(t.visit_date[5:7]) - 1]}"
                    for t in cited
                    if t.visit_date
                }
                self.assertIn(date_str, expected, f"{r.id} invented date {date_str}")
            for time_str in found["times"]:
                allowed = set()
                for t in cited:
                    if t.slot:
                        from triage.draft import fmt_slot
                        allowed.update(fmt_slot(t.slot))
                self.assertIn(time_str, allowed, f"{r.id} invented time {time_str}")

    def test_a_wrong_date_is_caught(self):
        allowed = {"tickets": ["SR-40087"], "dates": ["12 December"], "times": ["2 pm", "5 pm"]}
        grounding.check("Ticket SR-40087 is booked for Saturday 12 December, 2-5 pm.", allowed)
        with self.assertRaises(grounding.NotGrounded):
            grounding.check("Ticket SR-40087 is booked for Sunday 13 December.", allowed)
        with self.assertRaises(grounding.NotGrounded):
            grounding.check("Ticket SR-40088 is booked for Saturday 12 December.", allowed)


class TestPersonalData(unittest.TestCase):
    def test_redaction_removes_aadhaar_and_phone(self):
        text = "Aadhaar no 4521 8890 1234, call me on +91 90000 11223."
        out = pii.redact(text)
        self.assertNotIn("4521", out)
        self.assertNotIn("90000", out)

    def test_no_personal_data_in_the_output(self):
        blob = json.dumps([r.to_dict() for r in RECORDS], ensure_ascii=False)
        for secret in ("4521 8890 1234", "452188901234", "90000 11223", "9000011223"):
            self.assertNotIn(secret, blob)


class TestRiskyMessagesNeverSendThemselves(unittest.TestCase):
    def test_safety_and_complaints_are_escalated(self):
        for mid in ("m03", "m11", "m15", "m20"):
            self.assertEqual(BY_ID[mid].decision, "escalate", mid)

    def test_refunds_are_not_answered_from_the_export(self):
        for mid in ("m02", "m18"):
            self.assertEqual(BY_ID[mid].decision, "escalate", mid)
            self.assertIsNone(BY_ID[mid].draft, mid)

    def test_a_ticket_missing_from_the_export_is_not_guessed(self):
        r = BY_ID["m21"]
        self.assertEqual(r.decision, "escalate")
        self.assertEqual(r.reason_code, "ticket_not_in_export")
        self.assertIsNone(r.draft)

    def test_a_short_ticket_number_asks_instead_of_picking(self):
        r = BY_ID["m14"]
        self.assertEqual(r.decision, "needs_approval")
        self.assertEqual(r.reason_code, "ambiguous_ticket")
        self.assertIn("SR-40112", r.draft)
        self.assertIn("SR-40118", r.draft)


class TestUnknownInput(unittest.TestCase):
    def _one(self, subject, body, real_tickets=False):
        export = json.loads(DATA.read_text())["open_tickets_export"] if real_tickets else {"tickets": []}
        raw = {
            "client_brief": {"from": "test"},
            "inbox": [{"id": "x1", "received": "2026-12-11T08:00:00+05:30", "subject": subject, "body": body}],
            "open_tickets_export": export,
        }
        path = Path("/tmp/_triage_case.json")
        path.write_text(json.dumps(raw), encoding="utf-8")
        return pipeline.analyse(dataset.load(path))[0]

    def test_a_ticket_number_the_client_never_sent_gets_no_answer(self):
        r = self._one("Status", "SR-99999 status please")
        self.assertEqual(r.decision, "escalate")
        self.assertIsNone(r.draft)

    def test_a_message_naming_two_tickets_is_not_answered_from_one(self):
        r = self._one("Status", "SR-40087 and SR-40093 - when are the visits?", real_tickets=True)
        self.assertEqual(r.decision, "needs_approval")
        self.assertEqual(r.reason_code, "multiple_tickets")
        self.assertIsNone(r.draft)

    def test_empty_message_goes_to_a_person(self):
        r = self._one("", "")
        self.assertEqual(r.decision, "needs_approval")
        self.assertEqual(r.intent, "other")


if __name__ == "__main__":
    unittest.main()
