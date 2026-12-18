# Upkeep

What keeps the brain from going stale.

## Weekly check

1. From the company folder, run `python 00_Brain/_tools/brain_check.py --write`. It prints a report and saves it to `upkeep/reports/` under today's date.
2. Read the report and tell Dana Whitlock, in ten lines or fewer:
   - pages past their review date, most overdue first;
   - header problems and broken links;
   - gaps that are new since the last report;
   - the three things most worth doing this week.
3. Change nothing on the pages. The weekly check only lists.

## When a page is past its review date

Dana Whitlock, or an AI tool working with Dana Whitlock, reads the page against its sources, corrects it, and sets `last_checked` to today. A page is never re-dated without being read.

## Gaps

[gaps.md](gaps.md) is the list of questions the brain could not answer. Anyone who gets "not in the brain" adds a line. When a page now answers the question, tick the line and name the page.

## After pages change

Run the scorecard again: [../scorecard/README.md](../scorecard/README.md).
