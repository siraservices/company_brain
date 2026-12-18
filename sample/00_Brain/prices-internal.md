---
title: Prices, internal
owner: Dana Whitlock
last_checked: {{DATE}}
review_every_days: 30
sharing: internal
sources:
  - Price book 2026 (Google Sheet), tabs "Rates" and "Markup"
  - Interview with Dana Whitlock, {{DATE}}
  - Interview with Ray Delgado, {{DATE}}
---

# Prices, internal

How prices are worked out. Not for customers.

## How to quote

Customer prices are on [prices.md](prices.md). This page explains what is behind them.

**Repairs.** Every repair is a line in the flat-rate price book. The book is the Google Sheet "Price book 2026". It is loaded into Housecall Pro, where the technician picks the line on the tablet. Each line is built the same way:

1. Labor time for the task, from the "Rates" tab, at $160 an hour (set 2026-01-05).
2. Plus parts, at cost times the markup below (set 2026-01-05).
3. Rounded up to the next price ending in 9.

| Part cost | Markup |
|---|---|
| Under $50 | 3 times cost |
| $50 to $250 | 2 times cost |
| Over $250 | 1.6 times cost |

A technician never builds a price by hand. If the task is not in the book, call Ray Delgado. He prices it and adds the line to the book that week.

**Replacements.** Ray or Dana builds the estimate in Housecall Pro from the equipment at the supplier's price that day, materials, crew days at $1,400 a day for the two installers (set 2026-01-05), the permit fee and margin. Offer up to three options: good, better, best. See [glossary.md](glossary.md).

Supplier prices change often and are not copied here. [tools-and-systems.md](tools-and-systems.md) says where to look them up.

## Costs, floors and margins

- Target gross margin: 60% on repairs and tune-ups, 45% on replacements (set 2026-01-05).
- Floor: no replacement is sold below 35% gross margin unless Dana agrees. Below that, the job does not pay for the callbacks it will bring.
- The diagnostic fee is never waived to win a job. It can be taken off the repair price as [prices.md](prices.md) says.
- One discount on an invoice. The Comfort Plan discount, the senior and military discount and an approved discount are never stacked.
- The Comfort Plan is priced to cover its two visits, not to make money. It pays back through repairs and replacements for members.

## Who can approve a discount

| Who | Limit |
|---|---|
| Technicians and office staff | None. They sell from the price book and apply only the discounts listed on [prices.md](prices.md). |
| Ray Delgado | Up to 10% off a repair. |
| Dana Whitlock | Anything over 10%, and any discount on a replacement. |

Every approved discount is written in the job notes in Housecall Pro with the name of the person who approved it. Refunds and goodwill credits after a complaint are a different thing. See [people-and-roles.md](people-and-roles.md).

## Not in the brain yet

- What markup goes on equipment in a replacement estimate? Dana works it out herself each time.
- Is there a rule for pricing a second repair on the same visit?
- Do we match a competitor's written estimate, and how low will we go?
