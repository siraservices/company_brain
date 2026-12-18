# Page guide

How to write a page in a company brain. Read this before writing or changing any page.

## What a page is

One topic, on one screen or two, that answers the questions people really ask about it. A page is not a document dump and not a summary of everything in a folder. If a reader has to open the source to get the answer, the page has failed.

## The header

Every page starts with this block. The checker reads it.

```
---
title: Offers
owner: Pat Lee
last_checked: 2026-12-17
review_every_days: 90
sharing: public
sources:
  - Marketing/Brochure 2026.pdf
  - Price list (Google Doc, "Prices 2026")
  - Interview with Pat Lee, 2026-12-10
---
```

- `owner`: one named person. Not a team.
- `last_checked`: the day the owner, or someone working with the owner, last read the page against its sources. Set it when the page is written from sources. Never bump it without reading the page.
- `review_every_days`: 90 unless the page changes often. Use 30 for prices and client lists.
- `sharing`: `public`, `internal` or `restricted`. One level per page.
- `sources`: every file, system or conversation the page was written from, specific enough that someone else could find it. For a file, the path from the company folder. For a Google Doc or a system, its name. For a person, their name and the date.

## Rules for the body

1. **No invented facts.** Every fact on the page comes from a listed source. If you cannot find it, it does not go in the body. It goes under "Not in the brain yet".
2. **Say it the way the source says it.** Names, prices, dates and numbers are copied exactly. Do not round, tidy or improve them.
3. **Date anything that changes.** "Starter site: $1,500 (set 2026-11-13)" is a fact. "Starter site: $1,500" is a guess waiting to go stale.
4. **When two sources disagree, show both.** Give each with its date, say which is newer, and add the question to "Not in the brain yet". Do not pick a winner.
5. **Point to live figures, never copy them.** Status, balances, pipeline, stock and schedules live in a system. The page names the system and what to look up there.
6. **Short and plain.** Short sentences, tables for lists of like things, no sales language. Write for a new member of staff on their first day.
7. **Answer the obvious questions first.** Start each page with what people ask most.
8. **Link, do not repeat.** If another page holds the fact, link to it: `[prices.md](prices.md)`.
9. **End with "Not in the brain yet".** One bullet for each thing you looked for and did not find, written as the question someone would ask. Leave the heading in place even when the list is empty.

## Choosing a sharing level

| Level | Use it when | Examples |
|---|---|---|
| public | The company would say it to anyone, and usually already does on its website. | What we sell, list prices, published case studies. |
| internal | It helps do the work but is not for customers. | How to quote, who the ideal customer is, client names not yet public, sales scripts. |
| restricted | Seeing it could hurt the company or a person. | Bank and tax records, pay, ID documents, contracts, anything under a confidentiality agreement. |

A restricted page holds no restricted content. It says what the record is and where it is kept. If a page would mix two levels, split it into two pages, as with `prices.md` and `prices-internal.md`.

When unsure between two levels, choose the stricter one and list the question under "Not in the brain yet" for the owner to settle.

## Never on any page

- Passwords, API keys, recovery codes, PINs.
- Bank account, card, tax ID or licence numbers.
- Copies of ID documents.
- Pay, reviews, health or other personal details about staff.
- Anything a client gave the company in confidence.

If you find any of these while gathering, leave them out and tell the owner where you saw them.

## Adding and removing pages

The template's pages fit most small companies. Delete a page that does not apply. Add a page when a topic keeps coming up and has no home: give it the header, a link from the front page map, and the "Not in the brain yet" heading. The checker picks up any `.md` file at the top of the brain.

## After writing

From the company folder, run `python 00_Brain/_tools/brain_check.py`. Fix every header problem, broken link and page missing from the front page before calling the page done.
