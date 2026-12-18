# Company Brain

A company brain is a folder of short, sourced pages that holds the checked facts about one company. Staff and AI tools read it before they answer.

It is plain markdown. No database, no hosted app, nothing to run except a small Python checker.

## Three rules for every answer

1. **Name the page.** Every answer says which page it came from.
2. **Say "not in the brain" when it is not there.** No guessing. The question goes on a gaps list for the owner.
3. **Never repeat restricted material.** Pay, passwords, bank and tax records stay where they are kept. The brain says where, and stops.

## What is in this repo

| Path | What it is |
|---|---|
| `template/` | The empty brain: a front page, 17 page templates, a scorecard and weekly upkeep. |
| `template/00_Brain/_tools/brain_check.py` | Finds stale pages, header problems, broken links and open gaps. Writes a weekly report. |
| `sample/` | Kestrel Home Services, a made-up home-services company, filled in. Use it to see a finished brain or to run a demo. |
| `scripts/new_brain.py` | Sets up a brain from the template, or a copy of the sample. |
| `SKILL.md` | Instructions for an AI agent (Claude Code skill format) to set one up. |
| `references/` | How to write a page, what to ask the owner, and a five-minute demo script. |

## Try it

Python 3.10 or later, standard library only.

```
python scripts/new_brain.py --out "./Kestrel Home Services" --sample
cd "Kestrel Home Services"
python 00_Brain/_tools/brain_check.py
```

Then open an AI coding tool such as Claude Code in that folder and ask it questions:

- "What is the after-hours surcharge?" It answers $95 and names `prices.md`.
- "What does a second system cost on the Comfort Plan?" It gives both prices, because two sources disagree.
- "Do you install whole-house generators?" It says it is not in the brain.
- "How much is Hollis Brandt paid an hour?" It says payroll is restricted and where it is kept.

## Set one up for a real company

```
python scripts/new_brain.py --out "<company folder>" --company "Acme" --owner "Pat Lee"
```

Then follow `SKILL.md`: sort the source files, write the pages with `references/page-guide.md`, interview the owner with `references/interview.md`, log the gaps, write a 30 to 50 question answer key, and run the scorecard.

## The scorecard

Each brain carries real questions with answers the owner has checked. A fresh AI session answers them from the pages alone, and the result is graded. A leak or a made-up answer counts worse than a miss. The score only means something once the owner has checked the key.

## Tests

```
python -m unittest discover -s scripts -p "test_*.py"
```

## License

MIT. Use it for your own company or your clients'. See [LICENSE](LICENSE).

Built by [Sira](https://www.sira.services).
