"""Tests for the brain checker. Run from anywhere:

    python -m unittest discover -s "<this folder>" -p "test_*.py"
"""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "template" / "00_Brain" / "_tools"
sys.path.insert(0, str(TOOLS))

import brain_check as bc  # noqa: E402

TODAY = date(2026, 12, 17)
FIELDS = ("title", "owner", "last_checked", "review_every_days", "sharing")


def header(**over):
    f = dict(title="Offers", owner="Pat Lee", last_checked="2026-12-01",
             review_every_days="90", sharing="public", sources=["a.md"])
    f.update(over)
    lines = ["---"]
    lines += [f"{k}: {f[k]}" for k in FIELDS if f[k] is not None]
    if f["sources"] is not None:
        lines.append("sources:")
        lines += [f"  - {s}" for s in f["sources"]]
    lines.append("---")
    return "\n".join(lines) + "\n"


def page(body="# Offers\n\nText.\n", **over):
    return header(**over) + "\n" + body


KEY = """# Answer key

## Q1
- Kind: fact
- Question: What does the starter site cost?
- Expected: $1,500.
- Page: prices.md
- Checked: no

## Q2
- Kind: not-in-brain
- Question: Who is the accountant?
- Expected: Not in the brain.
- Page: none
- Checked: yes (2026-12-17)
"""


class BrainCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # A space in the path on purpose: folder names often have spaces.
        self.brain = Path(tmp.name) / "My Co" / "00_Brain"
        self.brain.mkdir(parents=True)

    def write(self, rel, text):
        p = self.brain / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            p.write_bytes(text)
        else:
            p.write_text(text, encoding="utf-8", newline="\n")
        return p

    def run_main(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            code = bc.main(["--brain", str(self.brain), *args])
        return code, out.getvalue()


class ParsePage(BrainCase):
    def test_clean_page_has_no_problems(self):
        p = bc.parse_page(self.write("offers.md", page()))
        self.assertEqual(p.problems, [])
        self.assertEqual(p.name, "offers.md")
        self.assertEqual(p.title, "Offers")
        self.assertEqual(p.owner, "Pat Lee")
        self.assertEqual(p.last_checked, date(2026, 12, 1))
        self.assertEqual(p.review_every_days, 90)
        self.assertEqual(p.sharing, "public")
        self.assertEqual(p.sources, ["a.md"])
        self.assertIn("Text.", p.body)

    def test_page_without_header_is_reported(self):
        p = bc.parse_page(self.write("note.md", "Just a note someone dropped in.\n"))
        self.assertTrue(any("no header" in x for x in p.problems), p.problems)
        self.assertIn("note.md", bc.build_report(self.brain, TODAY))

    def test_missing_field_is_reported(self):
        p = bc.parse_page(self.write("offers.md", page(owner=None)))
        self.assertTrue(any("owner" in x for x in p.problems), p.problems)

    def test_empty_sources_is_reported(self):
        p = bc.parse_page(self.write("offers.md", page(sources=[])))
        self.assertTrue(any("sources" in x for x in p.problems), p.problems)

    def test_unknown_sharing_is_reported(self):
        p = bc.parse_page(self.write("offers.md", page(sharing="secret")))
        self.assertTrue(any("sharing" in x for x in p.problems), p.problems)

    def test_bad_date_is_reported(self):
        for bad in ("12/17/2026", ""):
            p = bc.parse_page(self.write("offers.md", page(last_checked=bad)))
            self.assertIsNone(p.last_checked)
            self.assertTrue(any("last_checked" in x for x in p.problems), (bad, p.problems))

    def test_future_date_is_reported(self):
        path = self.write("offers.md", page(last_checked="2027-01-05"))
        p = bc.parse_page(path, TODAY)
        self.assertTrue(any("future" in x for x in p.problems), p.problems)

    def test_bad_review_period_is_reported(self):
        for bad in ("soon", "0", "-5"):
            p = bc.parse_page(self.write("offers.md", page(review_every_days=bad)))
            self.assertIsNone(p.review_every_days)
            self.assertTrue(any("review_every_days" in x for x in p.problems), (bad, p.problems))

    def test_bom_and_crlf_are_parsed(self):
        raw = b"\xef\xbb\xbf" + page().replace("\n", "\r\n").encode("utf-8")
        p = bc.parse_page(self.write("offers.md", raw))
        self.assertEqual(p.problems, [])
        self.assertEqual(p.title, "Offers")
        self.assertEqual(p.sources, ["a.md"])

    def test_unreadable_bytes_do_not_crash(self):
        p = bc.parse_page(self.write("odd.md", b"\xff\xfe\x00not text"))
        self.assertTrue(p.problems)


class LoadPages(BrainCase):
    def test_non_markdown_files_are_ignored(self):
        self.write("offers.md", page())
        self.write("README.md", "# Front page\n")
        self.write("desktop.ini", "[.ShellClassInfo]\n")
        self.write("notes.txt", "hello\n")
        self.write("scorecard/answer-key.md", KEY)
        self.assertEqual([p.name for p in bc.load_pages(self.brain)], ["offers.md"])

    def test_pages_are_sorted_by_name(self):
        for name in ("voice.md", "company.md", "offers.md"):
            self.write(name, page())
        self.assertEqual([p.name for p in bc.load_pages(self.brain)],
                         ["company.md", "offers.md", "voice.md"])


class Stale(BrainCase):
    def test_stale_page_days_overdue(self):
        self.write("offers.md", page(last_checked="2026-01-01", review_every_days="90"))
        stale = bc.stale_pages(bc.load_pages(self.brain), TODAY)
        self.assertEqual([(p.name, days) for p, days in stale], [("offers.md", 260)])

    def test_page_due_today_is_not_stale(self):
        due_today = (TODAY - timedelta(days=90)).isoformat()
        self.write("offers.md", page(last_checked=due_today, review_every_days="90"))
        self.assertEqual(bc.stale_pages(bc.load_pages(self.brain), TODAY), [])

    def test_page_with_no_date_is_not_counted_as_stale(self):
        self.write("offers.md", page(last_checked="someday"))
        self.assertEqual(bc.stale_pages(bc.load_pages(self.brain), TODAY), [])


class Links(BrainCase):
    def test_broken_link_is_found(self):
        self.write("README.md", "See [offers](offers.md) and [gone](missing.md).\n")
        self.write("offers.md", page())
        self.assertEqual(bc.broken_links(self.brain), [("README.md", "missing.md")])

    def test_link_with_anchor_and_space_resolves(self):
        self.write("other page.md", page())
        self.write("scorecard/README.md", "Back to [the front page](../README.md).\n")
        self.write("README.md", "# Front\n")
        (self.brain.parent / "outside.txt").write_text("x", encoding="utf-8")
        self.write("offers.md", page(body=(
            "[a](other%20page.md#part) [b](scorecard/README.md) "
            "[c](../outside.txt) [d](<other page.md>)\n")))
        self.assertEqual(bc.broken_links(self.brain), [])

    def test_web_links_are_skipped(self):
        self.write("offers.md", page(body=(
            "[a](https://www.example.com/x.md) [b](http://example.com) "
            "[c](mailto:a@example.com) [d](#top)\n")))
        self.assertEqual(bc.broken_links(self.brain), [])

    def test_links_inside_code_are_skipped(self):
        self.write("offers.md", page(body=(
            "Write links like `[text](page.md)`.\n\n```\n[x](nowhere.md)\n```\n")))
        self.assertEqual(bc.broken_links(self.brain), [])

    def test_page_missing_from_front_page(self):
        self.write("README.md", "- [Company](company.md)\n")
        self.write("company.md", page())
        self.write("offers.md", page())
        self.assertEqual(bc.unmapped_pages(self.brain, bc.load_pages(self.brain)), ["offers.md"])


class UnknownsAndGaps(BrainCase):
    def test_unknowns_are_listed(self):
        body = ("# Offers\n\nText.\n\n## Not in the brain yet\n\n"
                "_What the brain could not find._\n\n- Price of X\n- Who owns Y\n\n"
                "## Something else\n\n- not this\n")
        self.write("offers.md", page(body=body))
        self.assertEqual(bc.unknowns(bc.load_pages(self.brain)),
                         [("offers.md", "Price of X"), ("offers.md", "Who owns Y")])

    def test_open_gaps_ignore_closed_ones(self):
        self.write("upkeep/gaps.md", (
            "# Gaps\n\n- [ ] 2026-12-17 | Who is the accountant? | chat\n"
            "- [x] 2026-12-10 | What is the hourly rate? | chat | answered in prices.md\n"))
        self.assertEqual(bc.open_gaps(self.brain), ["2026-12-17 | Who is the accountant? | chat"])

    def test_missing_gaps_file_means_none(self):
        self.assertEqual(bc.open_gaps(self.brain), [])


class Scorecard(BrainCase):
    def test_answer_key_is_parsed(self):
        self.write("scorecard/answer-key.md", KEY)
        key = bc.answer_key(self.brain)
        self.assertEqual(len(key), 2)
        self.assertEqual(key[0], {
            "number": 1, "kind": "fact", "question": "What does the starter site cost?",
            "expected": "$1,500.", "page": "prices.md", "checked": "no"})
        self.assertEqual(key[1]["kind"], "not-in-brain")
        self.assertEqual(key[1]["checked"], "yes (2026-12-17)")

    def test_missing_answer_key_means_empty(self):
        self.assertEqual(bc.answer_key(self.brain), [])

    def test_questions_file_is_written(self):
        self.write("scorecard/answer-key.md", KEY)
        code, _ = self.run_main("--questions")
        self.assertEqual(code, 0)
        text = (self.brain / "scorecard" / "questions.md").read_text(encoding="utf-8")
        self.assertIn("1. What does the starter site cost?", text)
        self.assertIn("2. Who is the accountant?", text)
        self.assertNotIn("$1,500", text)
        self.assertNotIn("prices.md", text)

    def test_latest_scorecard_picks_newest(self):
        self.assertIsNone(bc.latest_scorecard(self.brain))
        self.write("scorecard/results/2026-11-01.md", "# Result\n\n**Score:** 30 of 40\n")
        self.write("scorecard/results/2026-12-17.md", "# Result\n\n**Score:** 36 of 40\n")
        self.write("scorecard/results/desktop.ini", "x")
        self.assertEqual(bc.latest_scorecard(self.brain), ("2026-12-17", "**Score:** 36 of 40"))


class Report(BrainCase):
    SECTIONS = ("## Summary", "## Pages past their review date", "## Header problems",
                "## Broken links", "## Pages missing from the front page",
                "## Not in the brain yet", "## Open gaps", "## Scorecard")

    def test_report_has_every_section(self):
        self.write("README.md", "- [Offers](offers.md)\n")
        self.write("offers.md", page(last_checked="2026-01-01"))
        report = bc.build_report(self.brain, TODAY)
        positions = [report.find(s) for s in self.SECTIONS]
        self.assertNotIn(-1, positions, report)
        self.assertEqual(positions, sorted(positions))
        self.assertIn("offers.md", report)
        self.assertIn("260 days overdue", report)

    def test_empty_brain_reports_without_crashing(self):
        report = bc.build_report(self.brain, TODAY)
        self.assertIn("## Summary", report)

    def test_report_counts_unchecked_answers(self):
        self.write("scorecard/answer-key.md", KEY)
        self.assertIn("1 of 2 answers not yet checked", bc.build_report(self.brain, TODAY))

    def test_write_saves_dated_report(self):
        self.write("offers.md", page())
        code, out = self.run_main("--today", "2026-12-17", "--write")
        self.assertEqual(code, 0)
        saved = self.brain / "upkeep" / "reports" / "2026-12-17.md"
        self.assertTrue(saved.exists())
        self.assertTrue(saved.read_text(encoding="utf-8").startswith("# Brain check"))
        self.assertIn("## Summary", out)

    def test_without_write_nothing_is_saved(self):
        self.write("offers.md", page())
        code, _ = self.run_main("--today", "2026-12-17")
        self.assertEqual(code, 0)
        self.assertFalse((self.brain / "upkeep" / "reports").exists())

    def test_missing_brain_exits_2(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = bc.main(["--brain", str(self.brain / "nowhere")])
        self.assertEqual(code, 2)

    def test_default_brain_is_the_folder_above_tools(self):
        self.assertEqual(bc.default_brain(), TOOLS.parent)


if __name__ == "__main__":
    unittest.main()
