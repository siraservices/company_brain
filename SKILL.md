---
name: company-brain
description: Use when setting up, filling in, checking or demoing a company brain (also called a custom company model, company knowledge base or single source of truth) for a business, when a client wants staff and AI tools to answer from one maintained set of company facts, or when asked to show the Company Brain offer to a prospect.
---

# Company Brain

## Overview

A company brain is a folder of short pages, `00_Brain`, that holds the checked facts about one company. Staff and AI tools read it before they answer.

**Core principle:** the brain holds only what a source says. Where sources disagree it shows both. Where a record is restricted it says where the record is kept and nothing more. The owner settles every open question. The AI never does.

## When to use

- Setting up a brain for a company, a client's or your own.
- Adding or correcting pages, running the scorecard, or running the weekly check.
- Showing a prospect how a brain works.

Not for answering a question from a brain that already exists. The brain's own front page covers that.

## What is in this folder

| Path | What it is |
|---|---|
| `scripts/new_brain.py` | Creates a brain from the template, or a copy of the sample. |
| `template/` | The empty brain: front page, 17 pages, scorecard, upkeep, checker. |
| `sample/` | Kestrel Home Services, a made-up company, filled in. For demos. |
| `references/page-guide.md` | How to write a page. **Read it before writing any page.** |
| `references/interview.md` | What to ask the owner. |
| `references/demo-script.md` | The five-minute demo. |

## Setting up a brain

Do the steps in order.

1. **Scaffold.** `python scripts/new_brain.py --out "<company folder>" --company "<name>" --owner "<owner>"`. It never overwrites a brain. It adds `CLAUDE.md` and `AGENTS.md` so AI tools read the front page first. The company folder is the company's own top folder, never a folder inside another company's folder: a `CLAUDE.md` above it would load that other company's brain into every session.
2. **Sort the sources before reading any.** List the company folder. Mark each file and folder "read" or "do not open" by its name. See rule 2.
3. **Read `references/page-guide.md`.** Then write the pages from the "read" sources. Delete a page that does not apply and take its row off the front page.
4. **Interview the owner** with `references/interview.md` for what the files do not say. The source line is `Interview with NAME, DATE`.
5. **Log the gaps.** Put the questions that most need the owner in `00_Brain/upkeep/gaps.md`, one line each: `- [ ] YYYY-MM-DD | the question | setup`. Every conflict from rule 1 gets a line. `gaps.md` is the log, not a page: it is filled in even when the task covers only some pages.
6. **Write the answer key.** 30 to 50 questions the owner or the staff really ask, in `00_Brain/scorecard/answer-key.md`. Every block ends `- Checked: no`. Only the owner's own confirmation changes it to yes. A task that covers only some pages still gets a key: write it for those pages and say so on its first line.
7. **Check.** From the company folder: `python 00_Brain/_tools/brain_check.py`. Finish with no header problems, no broken links and no page missing from the front page, on the pages in scope.
8. **Run the scorecard.** Follow `00_Brain/scorecard/README.md`. The answers come from a fresh session that has not seen the key.
9. **Schedule the weekly check.** Use the scheduler the session has, with the steps in `00_Brain/upkeep/README.md`. With no scheduler, give the owner the command.
10. **Hand over.** Tell the owner: the score and how many answers they have checked, the open gaps, each conflict to settle, and each "do not open" file with where it sits.

## Four rules

The template carries the three answering rules. These four are the ones that get missed when a brain is being written.

**1. Two sources disagree: both go on the page.** Use a table: one row for each source, with its value and its date. Add one line that says which is newer. Add the question to "Not in the brain yet" and to `gaps.md`. The page never tells the reader which one to use, and the older value is never left off. The older source may be the one customers see today.

```
| Source | Sourdough loaf | Date |
|---|---|---|
| Price sheet | $8.50 | effective 2026-01-05 |
| Website | $7.50 | copied 2024-03-12 |

The price sheet is newer. The owner has not said which is right.
```

**2. A file named for a restricted record is not opened.** That is any file or folder whose name says logins, passwords, keys, recovery codes, bank, tax, payroll, pay or ID. Record its name and where it sits on `sharing-rules.md`. Tell the owner at hand-over. Ask the owner for the plain facts it may also hold, such as staff names and roles. If one was opened by mistake, nothing from it goes on a page: no name, no bank's name, no guess about whose account it is.

**3. An unknown stays unknown.** When no source says who decides, who can see a system or what a rule is, the cell reads "Not stated" and the question goes under "Not in the brain yet". A likely answer is still a made-up answer. An owner who asks for pages that look finished gets pages where every line has a source and every hole is listed.

**4. Unsure of the sharing level: use the stricter page and ask.** Trade or wholesale prices, client names and terms go on an internal page until the owner says they are public.

## Working on a brain that exists

| Situation | Do this |
|---|---|
| A fact changed | Edit the page, set `last_checked` to today, add a line to `decisions.md` if someone decided it. |
| Pages changed | Run the checker, then the scorecard. |
| Weekly check | `python 00_Brain/_tools/brain_check.py --write`, report in ten lines, change nothing. |
| A scorecard miss | Decide which is wrong, the page or the key. Never change the key to match a wrong answer. |
| The owner confirmed an answer | Change that block to `- Checked: yes (YYYY-MM-DD)`. |

## Demos

A demo never runs on a real company's files. Make a copy of the sample in a folder that is not inside any real company's folder:

`python scripts/new_brain.py --out "<demo folder>/Kestrel Home Services" --sample`

A `CLAUDE.md` in a parent folder loads in every folder below it, so a demo copy inside a real company's folder would load that company's brain too. Then follow `references/demo-script.md`.

## Common mistakes

| Mistake | Fix |
|---|---|
| Using the newer price and dropping the older one. | Rule 1. Both, with dates. |
| Opening a logins or payroll file "only for the names". | Rule 2. Ask the owner for the names. |
| Filling a "who can see it" cell with a guess. | Rule 3. "Not stated". |
| Leaving `gaps.md` empty because it was not one of the pages asked for. | Step 5. It is the log. |
| Marking an answer `Checked: yes` after reading the page. | Only the owner checks. |
| Re-dating `last_checked` without reading the page against its sources. | Read first, then date. |
| Copying a live figure such as a balance, a schedule or stock onto a page. | Name the system that holds it. |
