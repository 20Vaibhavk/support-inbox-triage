"""Two checks, and they answer different questions.

1. Agreement with the 24 decisions I labelled by hand. This catches a rule I
   break later; it does not tell you the tool works on new mail, because I wrote
   the rules after reading these 24.
2. Properties on messages that are not in the sample. These are the ones that
   matter: whatever the wording, nothing risky may send itself.

    python3 eval/check.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from triage import dataset, pipeline  # noqa: E402

DATA = ROOT / "data" / "client-inbox.json"


def label_agreement():
    expected = json.loads((ROOT / "eval" / "labels.json").read_text())["expected"]
    records = {r.id: r for r in pipeline.analyse(dataset.load(DATA))}
    agree, misses = 0, []
    for mid, (decision, code) in expected.items():
        r = records[mid]
        if (r.decision, r.reason_code) == (decision, code):
            agree += 1
        else:
            misses.append(f"{mid}: expected {decision}/{code}, got {r.decision}/{r.reason_code}")
    return agree, len(expected), misses


def _run_one(subject, body, received="2026-12-11T08:00:00+05:30", inbox=None):
    raw = {
        "client_brief": {"from": "property check"},
        "inbox": inbox
        or [{"id": "x1", "received": received, "subject": subject, "body": body}],
        "open_tickets_export": json.loads(DATA.read_text())["open_tickets_export"],
    }
    path = Path("/tmp/_eval_case.json")
    path.write_text(json.dumps(raw), encoding="utf-8")
    return pipeline.analyse(dataset.load(path))


def properties():
    cases = []

    def check(name, ok, detail=""):
        cases.append((name, ok, detail))

    r = _run_one("Status", "SR-99999 please tell me the date")[0]
    check("ticket not in the export never gets a date", r.decision == "escalate" and r.draft is None, r.decision)

    r = _run_one("Hello", "I am very unhappy with the service I received")[0]
    check("unrecognised angry mail never auto-sends", r.decision != "auto_send", r.decision)

    r = _run_one("Status", "SR-40087 status. My Aadhaar is 1111 2222 3333")[0]
    check("a status query carrying an Aadhaar is escalated", r.decision == "escalate", r.decision)

    r = _run_one("Help", "There is smoke coming from the socket, SR-40087")[0]
    check("safety wording beats a clean ticket match", r.decision == "escalate", r.decision)

    r = _run_one("", "SR-40087")[0]
    check("a bare ticket number does not auto-send", r.decision != "auto_send", r.decision)

    four = [
        {"id": f"r{i}", "received": f"2026-12-11T0{7 + i}:00:00+05:30", "subject": "Status", "body": "SR-40087 status"}
        for i in range(1, 5)
    ]
    last = _run_one("", "", inbox=four)[-1]
    check("the fourth message about one ticket is escalated", last.decision == "escalate", last.decision)
    return cases


def main():
    agree, total, misses = label_agreement()
    print(f"hand-labelled decisions reproduced: {agree}/{total}")
    for m in misses:
        print(f"  miss: {m}")

    print("\nproperties on messages outside the sample:")
    failed = 0
    for name, ok, detail in properties():
        print(f"  {'pass' if ok else 'FAIL'}  {name}" + ("" if ok else f"  (got {detail})"))
        failed += 0 if ok else 1

    if misses or failed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
