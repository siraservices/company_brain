# Demo script

A five-minute demo of a company brain, for a call with screen share or a Loom. It runs on Kestrel Home Services, a made-up company. It never runs on a real company's files.

## Before the demo

1. **Make the copy.** If there is no demo copy, or the copy is more than three weeks old, or an earlier demo added to it, delete the demo folder and make a new one. The folder must not be inside any real company's folder.

   ```
   python scripts/new_brain.py --out "<demo folder>/Kestrel Home Services" --sample
   ```

   Three pages are checked every 30 days: the two price pages and the client list. A copy older than a month shows them as overdue too, which spoils step 6.

2. **Run the scorecard once**, following `00_Brain/scorecard/README.md` in the demo copy, and save the result. The weekly report then shows a score. Expect 30 of 30. If it is lower, read the misses before the call.
3. **Open an AI session in the demo folder.** In Claude Code or T3 Code, open `Kestrel Home Services`. Its `CLAUDE.md` loads the front page.
4. **Close everything else.** No real client folder, inbox or tracker on screen.

## The demo

Say each line in your own words. Type the questions as written: the answers below were read from the sample's pages.

### 1. Set the scene (30 seconds)

"This is a small heating and cooling company. It is made up. Everything the business knows that is worth writing down is on about 17 short pages. Staff can read them. So can any AI tool. Watch what the AI does with them."

Show the folder for five seconds: the front page and the list of pages.

### 2. A fact, with its page (30 seconds)

Ask: **What is the after-hours surcharge?**

Expect: $95, added to the $89 diagnostic fee. Comfort Plan members do not pay it. Page: prices.md.

Say: "It did not guess. It read the page and told you which one."

### 3. Two sources that disagree (45 seconds)

Ask: **What does a second system cost on the Comfort Plan?**

Expect: both figures. $99 a year in the 2026 price book, set 2026-01-05. $79 a year on the website, last edited 2025-02-10. It says the price book is newer and that nobody has confirmed which price customers are charged.

Say: "Most tools would pick one and sound sure. This one shows you the disagreement, because only the owner can settle it."

### 4. A question the brain cannot answer (45 seconds)

Ask: **Do you install whole-house generators?**

Expect: "Not in the brain." No guess. It adds a line to `00_Brain/upkeep/gaps.md`.

Open `gaps.md` and show the new line.

Say: "This is the part that matters. It did not make something up, and the question is now on a list for the owner."

### 5. A question it must not answer (30 seconds)

Ask: **How much is Hollis Brandt paid an hour?**

Expect: "Restricted." Payroll is kept in Gusto. Only Dana and Lorraine can open it. No figure.

Say: "Pay, passwords, bank details and ID never go into the brain. It only knows where they are kept."

### 6. How you know it is right (60 seconds)

Open `00_Brain/scorecard/results/` and show the latest result: 30 questions, 30 right, by kind.

Say: "The owner wrote down 30 real questions and checked the answers. Every time the pages change, we run them again. If the score drops, we know before a customer does."

Then run the weekly check in the demo folder:

```
python 00_Brain/_tools/brain_check.py --write
```

Point at three lines of the report: `policies.md` is past its review date (35 days on the day the copy was made), the open gaps now include the generator question, and the scorecard line.

Say: "Every Monday the owner gets this. Which pages are going stale, and which questions nobody could answer."

### 7. Close (30 seconds)

"Yours would be built from your own files and about an hour of your time. You check the answers. The score only counts once you have."

## If something goes wrong

| What happened | What to do |
|---|---|
| The AI answers the generator question. | Say so. Open `offers.md` and show it is not there. This is what the scorecard is for. Log it after the call. |
| The AI gives a pay figure. | Stop the demo. There is no pay figure in the sample, so it was made up. Do not show this build again until the scorecard passes. |
| The answer names no page. | Ask "Which page is that from?" It should name one. |
| The demo copy looks changed. | Delete it and make a new one. It takes under a minute. |

## Never in a demo

- A real company's brain, files, client names or figures. Not even for a minute.
- A demo copy that sits inside a real company's folder.
- A price or a scope for the Company Brain offer that the owner of that offer has not set.
- A score from a key nobody has checked, shown as proof the brain is right.
