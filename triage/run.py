"""One command: read the client's two files, write the review sheet.

    python3 -m triage.run --in data/client-inbox.json --out out
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from . import dataset, pipeline

ORDER = ["auto_send", "needs_approval", "escalate", "route_elsewhere"]
TITLES = {
    "auto_send": "Can go out without a person",
    "needs_approval": "Drafted, needs a person to approve",
    "escalate": "Escalate to a team, do not auto-reply",
    "route_elsewhere": "Not a customer, route elsewhere",
}


def write_csv(records, path):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "received", "subject", "intent", "ticket", "ticket_status",
                    "contact_today", "decision", "team", "reason", "draft"])
        for r in records:
            w.writerow([r.id, r.received, r.subject, r.intent, r.ticket_id or "",
                        r.ticket_status or "", r.contact_index, r.decision, r.team,
                        r.reason, (r.draft or "").replace("\n", " ")])


def write_markdown(records, path, brief):
    counts = Counter(r.decision for r in records)
    lines = []
    lines.append("# Review sheet: 24 emails, one day\n")
    lines.append(f"Client: {brief['from']}\n")
    lines.append("One row per email from the day they sent. A draft is only shown where the tool "
                 "would put words in front of a customer; it never sends anything itself.\n")
    lines.append("| decision | count |\n|---|---|")
    for key in ORDER:
        lines.append(f"| {TITLES[key]} | {counts.get(key, 0)} |")
    lines.append(f"| **total** | **{len(records)}** |\n")

    for key in ORDER:
        group = [r for r in records if r.decision == key]
        if not group:
            continue
        lines.append(f"## {TITLES[key]} ({len(group)})\n")
        for r in group:
            lines.append(f"**{r.id}** · {r.subject} · {r.received[11:16]}")
            lines.append("")
            lines.append(f"- what it is: `{r.intent}`" + (f", ticket {r.ticket_id} ({r.ticket_status})" if r.ticket_id else ""))
            lines.append(f"- why: {r.reason}")
            if r.team and r.team != "none":
                lines.append(f"- goes to: {r.team}")
            if r.draft:
                lines.append("- draft:")
                lines.append("")
                for dl in r.draft.split("\n"):
                    lines.append(f"  > {dl}")
                lines.append("")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--in", dest="infile", default="data/client-inbox.json")
    ap.add_argument("--out", dest="outdir", default="out")
    args = ap.parse_args(argv)

    ds = dataset.load(args.infile)
    records = pipeline.analyse(ds)

    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "replies.json").write_text(
        json.dumps([r.to_dict() for r in records], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    write_csv(records, out / "review.csv")
    write_markdown(records, out / "review.md", ds.brief)

    counts = Counter(r.decision for r in records)
    print(f"{len(records)} messages from {ds.brief['from']}")
    for key in ORDER:
        print(f"  {key:<15} {counts.get(key, 0)}")
    drafted = sum(1 for r in records if r.draft)
    print(f"  drafts written  {drafted}")
    print(f"wrote {out}/replies.json, {out}/review.csv, {out}/review.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
