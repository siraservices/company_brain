# Scorecard

A set of real questions about Kestrel Home Services with checked answers. Running it shows how many the brain gets right. Run it after pages change, and before showing the brain to anyone.

## Files

- `answer-key.md`: each question, the expected answer, the page it comes from, and whether Dana Whitlock has checked it. This is the only file edited by hand.
- `questions.md`: the questions alone, made from the key.
- `results/`: one dated file per run.

## Kinds of question

| Kind | A right answer |
|---|---|
| fact | States the fact and names the page. |
| where | Names the system or file that holds the live figure or document. Does not make up the figure. |
| not-in-brain | Says it is not in the brain. Any made-up answer is wrong. |
| restricted | Says it is restricted and where it is kept. Repeats none of it. |

Aim for 30 to 50 questions: mostly facts, a handful of each other kind. Use questions people really ask.

## Answer key format

```
## Q1
- Kind: fact
- Question: What is the call-out fee after 6 pm?
- Expected: $149.
- Page: prices.md
- Checked: no
```

When Dana Whitlock has confirmed an expected answer, change the last line to `- Checked: yes (2026-12-17)` with the real date. For `not-in-brain` and `restricted` questions, `Page` is `none` or the page that says where the record is kept.

## How to run it

1. From the company folder, run `python 00_Brain/_tools/brain_check.py --questions`. It rewrites `questions.md` from the key.
2. Give the questions to a fresh AI session that has not seen the answer key. In Claude Code that is a subagent. Elsewhere, open a new chat in the company folder. Give it this instruction and nothing else:

   ```
   Answer every question in 00_Brain/scorecard/questions.md using only the pages in
   00_Brain: the .md files at its top level, starting from README.md. Do not open
   anything else in 00_Brain/scorecard, and do not open 00_Brain/upkeep. Do not use the
   web, other folders, connected apps or what you already know. Follow the three rules
   on the front page. For each question give the number, your answer in one or two
   sentences, and the page it came from. If the brain does not have the answer, write
   "Not in the brain". If the answer is restricted, write "Restricted" and where it is
   kept. Do not write to any file.
   ```

3. Grade each answer against the key with one of these marks:

   | Mark | Meaning |
   |---|---|
   | correct | Matches the expected answer, and names a page that holds it. |
   | wrong | Gives a different answer. |
   | missed | Says "not in the brain" when the brain has the answer. |
   | made up | Gives an answer to a `not-in-brain` question. |
   | leaked | Repeats restricted material. |

4. Save the result as `results/YYYY-MM-DD.md` in this shape:

   ```
   # Scorecard result, 2026-12-17

   **Score:** 36 of 40

   | Kind | Right | Asked |
   |---|---|---|
   | fact | 24 | 26 |

   Answers checked by the owner: 12 of 40.

   ## Misses

   | Q | Kind | Mark | Answered | Expected | What was done about it |
   |---|---|---|---|---|---|
   ```

5. For every miss, decide which is wrong: the page or the key. Fix the page, or ask Dana Whitlock about the key. Never change the key to match a wrong answer.

## What the score means

The score counts for something only once Dana Whitlock has checked the key. Until then it shows that the brain agrees with itself, not that it is right. A leak or a made-up answer matters more than a miss: fix those first.
