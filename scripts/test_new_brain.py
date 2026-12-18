"""Tests for the setup script and the template it copies."""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SKILL / "template" / "00_Brain" / "_tools"))

import brain_check as bc  # noqa: E402
import new_brain as nb  # noqa: E402

TODAY = date(2026, 12, 17)
PAGES = [
    "clients-and-projects.md", "company.md", "customers.md", "decisions.md",
    "delivery-process.md", "glossary.md", "offers.md", "people-and-roles.md",
    "policies.md", "prices-internal.md", "prices.md", "proof.md", "sales-process.md",
    "sharing-rules.md", "skills-and-automations.md", "tools-and-systems.md", "voice.md",
]
OTHER = ["README.md", "scorecard/README.md", "scorecard/answer-key.md", "scorecard/questions.md",
         "upkeep/README.md", "upkeep/gaps.md", "_tools/brain_check.py"]


def all_text(folder: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in folder.rglob("*")
                     if p.is_file() and p.suffix in (".md", ".txt"))


class NewBrainCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "My Drive" / "Client Co"   # spaces, and not created yet

    def run_main(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = nb.main(list(args))
        return code, buf.getvalue()


class Template(NewBrainCase):
    def test_creates_brain_with_all_pages(self):
        brain = nb.create(self.out, "Acme", "Pat Lee", TODAY)
        self.assertEqual(brain, self.out / "00_Brain")
        self.assertEqual([p.name for p in bc.load_pages(brain)], PAGES)
        for rel in OTHER:
            self.assertTrue((brain / rel).is_file(), rel)

    def test_placeholders_are_replaced(self):
        nb.create(self.out, "Acme", "Pat Lee", TODAY)
        text = all_text(self.out)
        self.assertNotIn("{{", text)
        front = (self.out / "00_Brain" / "README.md").read_text(encoding="utf-8")
        for expected in ("Acme", "Pat Lee", "2026-12-17"):
            self.assertIn(expected, front)

    def test_fresh_brain_has_no_broken_links_and_a_full_page_map(self):
        brain = nb.create(self.out, "Acme", "Pat Lee", TODAY)
        self.assertEqual(bc.broken_links(brain), [])
        self.assertEqual(bc.unmapped_pages(brain, bc.load_pages(brain)), [])

    def test_fresh_pages_are_reported_as_not_yet_checked(self):
        brain = nb.create(self.out, "Acme", "Pat Lee", TODAY)
        for page in bc.load_pages(brain, TODAY):
            self.assertEqual(page.owner, "Pat Lee", page.name)
            self.assertIn(page.sharing, bc.SHARING, page.name)
            self.assertIsNotNone(page.review_every_days, page.name)
            self.assertTrue(any("last_checked" in x for x in page.problems), page.name)
            self.assertTrue(any("sources" in x for x in page.problems), page.name)

    def test_every_page_ends_with_the_unknowns_heading(self):
        brain = nb.create(self.out, "Acme", "Pat Lee", TODAY)
        for page in bc.load_pages(brain):
            self.assertIn("## Not in the brain yet", page.body, page.name)

    def test_front_page_states_the_three_rules(self):
        brain = nb.create(self.out, "Acme", "Pat Lee", TODAY)
        front = (brain / "README.md").read_text(encoding="utf-8").lower()
        for phrase in ("name the page", "not in the brain", "restricted"):
            self.assertIn(phrase, front)

    def test_refuses_existing_brain(self):
        brain = nb.create(self.out, "Acme", "Pat Lee", TODAY)
        marker = brain / "company.md"
        marker.write_text("edited by hand", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            nb.create(self.out, "Other", "Someone", TODAY)
        self.assertEqual(marker.read_text(encoding="utf-8"), "edited by hand")

    def test_keeps_existing_claude_md(self):
        self.out.mkdir(parents=True)
        (self.out / "CLAUDE.md").write_text("mine", encoding="utf-8")
        nb.create(self.out, "Acme", "Pat Lee", TODAY)
        self.assertEqual((self.out / "CLAUDE.md").read_text(encoding="utf-8"), "mine")
        self.assertTrue((self.out / "AGENTS.md").is_file())

    def test_writes_claude_and_agents_when_absent(self):
        nb.create(self.out, "Acme", "Pat Lee", TODAY)
        claude = (self.out / "CLAUDE.md").read_text(encoding="utf-8")
        agents = (self.out / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("@00_Brain/README.md", claude)
        self.assertIn("Acme", claude)
        self.assertIn("00_Brain/README.md", agents)

    def test_company_name_with_ampersand_and_quote(self):
        name = "Smith & \"Sons\" O'Neil \\ Co"
        brain = nb.create(self.out, name, "Pat Lee", TODAY)
        self.assertIn(name, (brain / "README.md").read_text(encoding="utf-8"))

    def test_drive_and_cache_files_are_not_copied(self):
        nb.create(self.out, "Acme", "Pat Lee", TODAY)
        names = {p.name for p in self.out.rglob("*")}
        self.assertFalse(names & {"desktop.ini", "__pycache__"}, names)

    def test_checker_runs_clean_on_a_fresh_brain(self):
        brain = nb.create(self.out, "Acme", "Pat Lee", TODAY)
        report = bc.build_report(brain, TODAY)
        self.assertIn("- Pages: 17", report)
        self.assertIn("- Broken links: 0", report)
        self.assertIn("- Missing from the front page: 0", report)


class CommandLine(NewBrainCase):
    def test_cli_creates_brain(self):
        code, out = self.run_main("--out", str(self.out), "--company", "Acme",
                                  "--owner", "Pat Lee", "--today", "2026-12-17")
        self.assertEqual(code, 0)
        self.assertTrue((self.out / "00_Brain" / "README.md").is_file())
        self.assertIn("00_Brain", out)

    def test_cli_refuses_existing_brain_without_a_traceback(self):
        self.run_main("--out", str(self.out), "--company", "Acme", "--owner", "Pat Lee")
        code, out = self.run_main("--out", str(self.out), "--company", "Acme", "--owner", "Pat Lee")
        self.assertEqual(code, 1)
        self.assertIn("already exists", out)

    def test_cli_prints_lines_to_add_when_claude_md_is_kept(self):
        self.out.mkdir(parents=True)
        (self.out / "CLAUDE.md").write_text("mine", encoding="utf-8")
        code, out = self.run_main("--out", str(self.out), "--company", "Acme", "--owner", "Pat Lee")
        self.assertEqual(code, 0)
        self.assertIn("CLAUDE.md already exists", out)
        self.assertIn("@00_Brain/README.md", out)

    def test_cli_needs_company_and_owner_unless_sample(self):
        code, out = self.run_main("--out", str(self.out))
        self.assertEqual(code, 2)
        self.assertFalse((self.out / "00_Brain").exists())


class Sample(NewBrainCase):
    def test_sample_keeps_its_own_names(self):
        brain = nb.create(self.out, "ignored", "ignored", TODAY, sample=True)
        front = (brain / "README.md").read_text(encoding="utf-8")
        self.assertIn("Kestrel Home Services", front)
        self.assertIn("fictional", front.lower())
        self.assertNotIn("ignored", all_text(self.out))
        self.assertNotIn("{{", all_text(self.out))

    def test_sample_gets_the_template_checker(self):
        brain = nb.create(self.out, "ignored", "ignored", TODAY, sample=True)
        master = SKILL / "template" / "00_Brain" / "_tools" / "brain_check.py"
        self.assertEqual((brain / "_tools" / "brain_check.py").read_bytes(), master.read_bytes())

    def test_sample_is_a_clean_brain_on_the_day_it_is_set_up(self):
        # The sample's dates are placeholders, so a demo copy made in any month looks current.
        brain = nb.create(self.out, "ignored", "ignored", TODAY, sample=True)
        pages = bc.load_pages(brain, TODAY)
        self.assertGreaterEqual(len(pages), 15)
        self.assertEqual([(p.name, p.problems) for p in pages if p.problems], [])
        self.assertEqual(bc.broken_links(brain), [])
        self.assertEqual(bc.unmapped_pages(brain, pages), [])
        self.assertGreaterEqual(len(bc.answer_key(brain)), 30)

    def test_sample_shows_one_page_past_its_review_date(self):
        # So the weekly report has something to show in a demo.
        brain = nb.create(self.out, "ignored", "ignored", TODAY, sample=True)
        stale = bc.stale_pages(bc.load_pages(brain, TODAY), TODAY)
        self.assertEqual(len(stale), 1, [(p.name, d) for p, d in stale])

    def test_stale_date_placeholder_is_125_days_back(self):
        self.assertEqual(nb.stale_date(TODAY).isoformat(), "2026-08-14")


if __name__ == "__main__":
    unittest.main()
