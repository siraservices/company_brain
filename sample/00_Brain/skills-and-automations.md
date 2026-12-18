---
title: Skills and automations
owner: Dana Whitlock
last_checked: {{DATE}}
review_every_days: 90
sharing: internal
sources:
  - Housecall Pro settings, automatic messages, read {{DATE}}
  - Zapier account, list of Zaps, read {{DATE}}
  - Google Drive folder "Office/AI skills", read {{DATE}}
  - Interview with Lorraine Bexley and Marcus Oyelaran, {{DATE}}
---

# Skills and automations

What AI skills exist and what runs on its own.

## AI skills

Skills are kept in Drive > Office > AI skills, one folder for each. An AI skill drafts. A person reads the draft and sends it.

| Skill | What it does | Who uses it |
|---|---|---|
| estimate-follow-up | Drafts the notes for a follow-up call and the 14-day email for an open estimate, in the words [voice.md](voice.md) asks for. | Tess Calloway |
| review-reply | Drafts a reply to a Google review. Dana Whitlock approves every reply before it is posted. | Tess, then Dana |
| company-brain | Answers questions from this brain and runs the weekly check in [upkeep/README.md](upkeep/README.md). | Lorraine Bexley |

No AI tool sends a message to a customer by itself. None can open payroll or the Admin folder.

## Automations

| What runs | When | Where it writes | Who is told when it fails |
|---|---|---|---|
| Booking confirmation text | When a visit is booked | Housecall Pro sends it to the customer | Marcus Oyelaran sees "failed" on the job |
| "On my way" text | When the technician taps it in the app | Housecall Pro sends it to the customer | The technician |
| Review request text | 2 hours after a job is marked Done | Housecall Pro sends it to the customer | Nobody. Tess checks the sent list on Fridays |
| Tune-up reminder to Comfort Plan members | 1 March and 1 September | Housecall Pro sends an email and a text | Tess |
| Comfort Plan renewal notice | 30 days before the renewal date | Housecall Pro sends an email | Lorraine |
| Invoices and payments to the books | Every night | Housecall Pro writes to QuickBooks Online | Lorraine gets an email from Housecall Pro |
| Website contact form to a lead | When a form is sent | Zapier makes a lead in Housecall Pro and emails the office | Lorraine gets an email from Zapier |
| Low review alert | When a 1-star or 2-star Google review is posted | Zapier emails Dana | Lorraine gets an email from Zapier |
| Low stock email | Mondays at 6:00 am | A script on the Van stock sheet emails Marcus the items below their minimum | Nobody. Marcus notices if it does not arrive |

## Not in the brain yet

- Who can fix the low stock script if it breaks? Marcus wrote it and there are no notes.
- Is a review request sent after a callback or a complaint? It should not be, and nobody has checked.
- Which Zapier plan are we on, and how close are we to its limit?
