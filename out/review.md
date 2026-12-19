# Review sheet: 24 emails, one day

Client: Head of Customer Operations, Kelvin Home Appliances (made-up client)

One row per email from the day they sent. A draft is only shown where the tool would put words in front of a customer; it never sends anything itself.

| decision | count |
|---|---|
| Can go out without a person | 7 |
| Drafted, needs a person to approve | 6 |
| Escalate to a team, do not auto-reply | 9 |
| Not a customer, route elsewhere | 2 |
| **total** | **24** |

## Can go out without a person (7)

**m01** · Where is my technician? · 08:02

- what it is: `status`, ticket SR-40112 (scheduled)
- why: SR-40112 is scheduled in their export, so the answer is a fact from their own system.
- draft:

  > Hello,
  > 
  > Ticket SR-40112 (Split AC) is booked for Friday 11 December, between 10 am and 1 pm.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m05** · Status of my service request · 09:05

- what it is: `status`, ticket SR-40087 (scheduled)
- why: SR-40087 is scheduled in their export, so the answer is a fact from their own system.
- draft:

  > Hello,
  > 
  > Ticket SR-40087 (Split AC) is booked for Saturday 12 December, between 2 pm and 5 pm.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m09** · When will my service happen · 10:18

- what it is: `status`, ticket SR-40155 (scheduled)
- why: SR-40155 is scheduled in their export, so the answer is a fact from their own system.
- draft:

  > Hello,
  > 
  > Ticket SR-40155 (Dishwasher) is booked for Tuesday 15 December, between 10 am and 1 pm.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m12** · Service request status · 11:14

- what it is: `status`, ticket SR-40099 (scheduled)
- why: SR-40099 is scheduled in their export, so the answer is a fact from their own system.
- draft:

  > Hello,
  > 
  > Ticket SR-40099 (Refrigerator) is booked for Saturday 12 December, between 10 am and 1 pm.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m17** · Technician visit · 13:10

- what it is: `status`, ticket SR-40144 (scheduled)
- why: SR-40144 is scheduled in their export, so the answer is a fact from their own system.
- draft:

  > Hello,
  > 
  > Ticket SR-40144 (Split AC) is booked for Saturday 12 December, between 2 pm and 5 pm.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m19** · Status · 14:02

- what it is: `status`, ticket SR-40118 (scheduled)
- why: SR-40118 is scheduled in their export, so the answer is a fact from their own system.
- draft:

  > Hello,
  > 
  > Ticket SR-40118 (Water purifier) is booked for Sunday 13 December, between 10 am and 1 pm.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m24** · service request · 16:40

- what it is: `status`, ticket SR-40133 (scheduled)
- why: SR-40133 is scheduled in their export, so the answer is a fact from their own system.
- draft:

  > Namaste,
  > 
  > Ticket SR-40133 (Microwave) 14 December (Monday) ko 2 pm se 5 pm ke beech scheduled hai.
  > 
  > Thanks,
  > Kelvin Home Appliances support


## Drafted, needs a person to approve (6)

**m04** · technician kab aayega · 08:47

- what it is: `status`, ticket SR-40130 (unassigned)
- why: SR-40130 is unassigned, so there is no date to confirm. A person should add the next step.
- goes to: scheduling
- draft:

  > Namaste,
  > 
  > Ticket SR-40130 (Refrigerator) abhi kisi technician ko assign nahi hua hai, isliye visit ki date abhi tay nahi hai.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m07** · Re: Where is my technician? · 09:41

- what it is: `status`, ticket SR-40112 (scheduled)
- why: Second message about SR-40112 today. Send a person-checked reply.
- goes to: support
- draft:

  > Hello,
  > 
  > We can see this is your second email about SR-40112 today. Ticket SR-40112 (Split AC) is booked for Friday 11 December, between 10 am and 1 pm.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m10** · Status · 10:33

- what it is: `status`, ticket SR-40102 (awaiting_part)
- why: SR-40102 is awaiting_part, so there is no date to confirm. A person should add the next step.
- goes to: scheduling
- draft:

  > Hello,
  > 
  > Ticket SR-40102 (Chimney) is waiting on a part, so there is no visit date yet.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m14** · Status update needed · 12:05

- what it is: `status`, ticket SR-4011 (None)
- why: Ticket number typed is short; it could be SR-40112, SR-40118. Confirm before replying.
- goes to: support
- draft:

  > Hello,
  > 
  > The number in your email, SR-4011, matches more than one ticket in our system: SR-40112 or SR-40118. Could you send the full number so we check the right one?
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m22** · Status please · 15:30

- what it is: `status`, ticket SR-40099 (scheduled)
- why: Second message about SR-40099 today. Send a person-checked reply.
- goes to: support
- draft:

  > Hello,
  > 
  > We can see this is your second email about SR-40099 today. Ticket SR-40099 (Refrigerator) is booked for Saturday 12 December, between 10 am and 1 pm.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m23** · Geyser installation · 16:12

- what it is: `booking_request`
- why: New installation request. Their booking process and pricing are not in the data, so a person answers.
- goes to: bookings
- draft:

  > Hello,
  > 
  > Thanks for writing about the installation. To book it we need three things: the model, the invoice or order number, and the installation address with pincode. Send those and we will take it from there.
  > 
  > Thanks,
  > Kelvin Home Appliances support


## Escalate to a team, do not auto-reply (9)

**m02** · Refund · 08:15

- what it is: `refund`
- why: Refund question, and what they sent has no order or refund record. Nothing true can be said without it.
- goes to: refunds
**m03** · washing machine leaking AGAIN · 08:31

- what it is: `complaint`, ticket SR-39877 (closed)
- why: Complaint, not a status question. An apology or a promise is a decision, so it goes to a person.
- goes to: service quality
**m08** · Warranty claim documents · 10:02

- what it is: `warranty_documents`, ticket SR-40141 (awaiting_documents)
- why: Contains an Aadhaar number. Needs the warranty documents process and a human eye.
- goes to: warranty documents
**m11** · Burning smell from the microwave · 10:59

- what it is: `safety`
- why: Customer reports burning smell and the unit is off. Needs a person now; never an auto-reply.
- goes to: service desk, urgent
- draft:

  > Hello,
  > 
  > Please stop using the appliance and keep it unplugged. We are treating this as urgent and someone from our service team will contact you.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m13** · Cancel my service request · 11:40

- what it is: `cancellation`, ticket SR-40126 (scheduled)
- why: Asks for a ticket to be cancelled. That is a change in the field-service system, not a reply.
- goes to: scheduling
- draft:

  > Hello,
  > 
  > We have your request to cancel SR-40126 (Top-load washer). Our scheduling team will confirm the cancellation on this email.
  > 
  > Thanks,
  > Kelvin Home Appliances support

**m15** · Re: Re: Where is my technician? · 12:22

- what it is: `complaint`, ticket SR-40112 (scheduled)
- why: Complaint, not a status question. An apology or a promise is a decision, so it goes to a person.
- goes to: service quality
**m18** · Refund status KH-77960 · 13:36

- what it is: `refund`
- why: Refund question, and what they sent has no order or refund record. Nothing true can be said without it.
- goes to: refunds
**m20** · Wrong technician behaviour · 14:25

- what it is: `complaint`, ticket SR-40093 (closed)
- why: Complaint, not a status question. An apology or a promise is a decision, so it goes to a person.
- goes to: service quality
**m21** · Service date? · 15:01

- what it is: `status`, ticket SR-40160 (None)
- why: SR-40160 is not in the ticket export they sent. Check the live system before replying.
- goes to: data gap

## Not a customer, route elsewhere (2)

**m06** · Invoice 2291 – payment reminder · 09:20

- what it is: `supplier_invoice`
- why: Supplier chasing an invoice. Belongs with accounts payable, not support.
- goes to: accounts payable
**m16** · Partnership · 12:48

- what it is: `vendor_pitch`
- why: A sales pitch, not a customer. Nothing to reply to from support.
- goes to: sales / archive
