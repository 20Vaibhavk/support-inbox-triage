**To:** Head of Customer Operations, Kelvin Home Appliances  
**Subject:** Your support inbox: what I built from Thursday's data, and one thing I'd change about the ask

You asked for AI that replies to every email in your support inbox, live by Monday. I built the first version against the day of mail and the ticket export you sent. Here is what it does, and where I think the ask needs changing.

**What it does.** It reads each email, works out what the customer wants, and looks the ticket up in your export. Where the answer is already a fact in your system, it writes the reply. Where it is not, it sends the message to the person or team who can answer it, with the reason attached. It ran on all 24 of Thursday's emails and produced a decision and a reason for every one.

**What happened on your 24.** Seven could be answered from your own ticket data: "when is my technician coming" has a real answer in the export. Six were drafted but held for a person, because there is no date to give yet or because the customer had already written twice that morning. Nine went to a team: a burning smell, three complaints including a threat of the consumer forum, two refunds, a cancellation, one ticket number that is not in your export at all, and a warranty claim that arrived with an Aadhaar number in the email. Two were not customers: a supplier chasing an invoice, and a sales pitch.

**Where I'd push back.** Three things.

"Reply to every email automatically" is the wrong target. Two of the 24 are not customer service questions at all, and another ten cannot be answered from the data you sent. Automating those means guessing, and a wrong guess to a customer who is already angry costs more than the reply saves.

The data is missing what the hardest emails need. Refunds quote order numbers, and there are no order or refund records. One customer quotes a ticket that is not in the export, so either the export was incomplete or the number is wrong. Both are worth fixing before anything goes live.

Auto-replying to complaints and safety reports is a risk I would not take. Those need a person, quickly. The value here is getting them to the right person in seconds, not answering them.

**What I'd do next.** Two weeks: read-only access to the field-service system so ticket status is live, and an order lookup for refunds. Then a review queue for the held messages, keeping your team's edits, because those edits are how the system learns what a good reply looks like here. I would widen what sends itself one request type at a time, and only after a week of sampled auto-replies comes back clean.

One number to plan with: about 70% of this inbox needs a human glance. At 1,800 emails a week that is roughly 250 messages a day of review, which is worth sizing before you commit to Monday.

Everything is in the repository, including the output for all 24 messages.
