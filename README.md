# Auto-replies for a support inbox: the first hour

A small tool that reads one day of a support inbox and decides, for every
message, whether it can be answered automatically, has to be approved by a
person first, or has to go to a specific team. Where a reply is safe, it writes
one, using only facts from the client's own ticket export.

It is deliberately not "reply to everything". See **What it does not do**.

## Run it

```
python3 -m triage.run --in data/client-inbox.json --out out
```

Python 3.10 or newer. No dependencies, no model API, no keys. It writes:

- `out/review.md` - the sheet I would put in front of the client's team
- `out/review.csv` - the same, one row per message
- `out/replies.json` - every message with its decision, the reason and the draft

Output for all 24 messages is committed under `out/`, so you can read it without
running anything.

## What it does on the 24 emails

| decision | count | meaning |
|---|---|---|
| can go out without a person | 7 | the answer is a fact in their ticket export |
| drafted, needs a person to approve | 6 | answerable, but no date to give, or the same ticket again |
| escalate to a team, no auto-reply | 9 | safety, complaints, refunds, a missing ticket, an action |
| not a customer, route elsewhere | 2 | a supplier invoice and a sales pitch |

So on the first day, 7 of 24 could be answered by machine. The other 17 need a
person, and 9 of those need a person quickly.

## How it decides

Four steps per message, in `triage/`:

1. `pii.py` - strip Aadhaar and phone numbers before anything else looks at the
   message. The sample inbox has one of each.
2. `classify.py` - what kind of message is it (safety, complaint, refund,
   supplier, sales pitch, cancellation, booking, documents, status), what
   language, and how many times this customer has written about the same ticket
   today.
3. `tickets.py` - the ticket number, matched exactly against the export. A short
   number is treated as ambiguous, never completed. A number that is not in the
   export is reported as a gap.
4. `decide.py` - the decision, the reason and the team. Rules are ordered, so
   safety beats status even when the message has a clean ticket number.

`draft.py` writes the reply. `grounding.py` then checks it: every ticket number,
date and time in a draft has to exist in the record it came from, or the run
fails instead of producing the draft.

No relative dates. A draft says "Friday 11 December", never "today", because a
draft approved on Monday has to still be true when it goes out.

## What it does not do

- **It does not send anything.** There is no mail integration. Every draft is
  output for a person.
- **It cannot answer refunds.** The data has order numbers (`KH-...`) but no
  order or refund records, so refunds are escalated with no draft rather than a
  guess.
- **It cannot see the live system.** `SR-40160` is in an email but not in the
  export, so that one is flagged, not answered.
- **It has no idea about tone.** The drafts are factual and a bit flat. A person
  approving them is also fixing the tone.
- **It is rules, not a model.** It will miss phrasing nobody wrote a rule for.
  That is why anything unrecognised goes to a person and never auto-sends.
- **The classifier is unproven on new mail.** See below.
- **Its complaint and safety detection is a fixed word list.** A complaint
  worded outside that list ("the technician did not show up") can still
  auto-send if it has a ticket number and a status word. A message naming
  several tickets is held for a person, but the wording gap is not fixed.

## Tests

```
python3 -m unittest discover -s tests -v
```

13 tests. The ones I care about: no draft may cite a ticket, date or time that
is not in the client's data (and a deliberately wrong date must fail); no
Aadhaar or phone number may reach the output; safety, complaint and refund
messages may never auto-send; a ticket missing from the export gets no draft.
A message naming two tickets is never answered from just one.

## Eval

```
python3 eval/check.py
```

Two different things, deliberately separated:

- **24/24 agreement** with the decisions I wrote by hand for these 24 messages.
  That is a regression check. I wrote the rules after reading these messages, so
  it says nothing about new mail.
- **6 property checks** on messages that are not in the sample: an unknown
  ticket number, an angry message with no keywords, a status query carrying an
  Aadhaar, a safety report with a clean ticket match, a bare ticket number, and a
  fourth message about one ticket. All six behave: nothing risky auto-sends.

The honest gap: 24 hand-labelled examples is a smoke test, not an eval set. The
next step is a few hundred real messages with a person's decision on each.

## What I would do next, in order

1. Read-only access to the field-service system, so ticket status is live
   instead of a Thursday export.
2. An order and refund lookup, which unlocks the 2 refund emails and probably
   another fifth of the inbox.
3. A review queue where the 17 held messages are approved or edited, and the
   edits are kept. Those edits are the training data for what "good" means here.
4. Widen auto-send one intent at a time, and only when a week of sampled
   auto-sends comes back with no wrong answers.

At 1,800 emails a week the tool itself is not the bottleneck: the sample day is
15x smaller than a real day, and one process handles that in seconds. The
bottleneck is the 17 of 24 that need a person, which scales to roughly 250
messages a day of review. That number, not the model bill, is the thing to
budget for.

## How this was built

The brief asks for Codex. The first version was not built in it: I could not get
a Codex session signed in at the start, so it was written in plain Python by an
AI assistant working with me, and every decision above is checked by the tests
and the eval rather than by trust. Once Codex was installed and signed in, I ran
it over the repo for the review below.

After the first version I ran Codex over the repo. It found the gap above and a
bug where a message naming two tickets was answered from only the first. I fixed
the second one and added a test. The first is still open.
