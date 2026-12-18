"""Check a company brain and print a report.

    python brain_check.py                 report on the brain this script sits in
    python brain_check.py --write         also save it to upkeep/reports/<today>.md
    python brain_check.py --questions     rewrite scorecard/questions.md from the answer key
    python brain_check.py --brain PATH    check a different brain folder

It only reads pages and writes reports. It never edits a page.
Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import unquote

SHARING = ("public", "internal", "restricted")
REQUIRED = ("title", "owner", "last_checked", "review_every_days", "sharing")
UNKNOWNS_HEADING = "not in the brain yet"

_LINK = re.compile(r"\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
_FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.S | re.M)
_INLINE_CODE = re.compile(r"`[^`\n]*`")
_SKIP = ("http://", "https://", "mailto:", "tel:", "#")


@dataclass
class Page:
    name: str
    title: str = ""
    owner: str = ""
    last_checked: date | None = None
    review_every_days: int | None = None
    sharing: str = ""
    sources: list[str] = field(default_factory=list)
    body: str = ""
    problems: list[str] = field(default_factory=list)


def default_brain() -> Path:
    return Path(__file__).resolve().parent.parent


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")


def _split_header(text: str) -> tuple[dict[str, str], list[str], str] | None:
    """Return (fields, sources, body), or None when the file has no header block."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None
    fields: dict[str, str] = {}
    sources: list[str] = []
    in_sources = False
    for line in lines[1:end]:
        stripped = line.strip()
        if not stripped:
            continue
        if in_sources and stripped.startswith("- "):
            item = stripped[2:].strip()
            if item:
                sources.append(item)
            continue
        key, sep, value = stripped.partition(":")
        if not sep:
            continue
        key = key.strip().lower()
        in_sources = key == "sources"
        if not in_sources:
            fields[key] = value.strip()
    return fields, sources, "\n".join(lines[end + 1:])


def parse_page(path: Path, today: date | None = None) -> Page:
    page = Page(name=path.name)
    parts = _split_header(_read(path))
    if parts is None:
        page.problems.append("no header: the page must start with a block between two --- lines")
        return page
    fields, page.sources, page.body = parts

    for key in REQUIRED:
        if key not in fields:
            page.problems.append(f"{key} is missing")
    page.title = fields.get("title", "")
    page.owner = fields.get("owner", "")
    page.sharing = fields.get("sharing", "").lower()
    for key in ("title", "owner"):
        if key in fields and not fields[key]:
            page.problems.append(f"{key} is empty")

    if "sharing" in fields and page.sharing not in SHARING:
        page.problems.append(
            f"sharing is '{fields['sharing']}', it must be one of: {', '.join(SHARING)}")

    if "last_checked" in fields:
        try:
            page.last_checked = date.fromisoformat(fields["last_checked"])
        except ValueError:
            page.problems.append(
                f"last_checked is '{fields['last_checked']}', it must be a date like 2026-12-17")
        else:
            if today is not None and page.last_checked > today:
                page.problems.append(
                    f"last_checked is {page.last_checked}, which is in the future")

    if "review_every_days" in fields:
        raw = fields["review_every_days"]
        if raw.isdigit() and int(raw) > 0:
            page.review_every_days = int(raw)
        else:
            page.problems.append(
                f"review_every_days is '{raw}', it must be a whole number of days above zero")

    if not page.sources:
        page.problems.append("sources is missing or empty: list what the page was written from")
    return page


def _markdown_files(folder: Path) -> list[Path]:
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".md")


def load_pages(brain: Path, today: date | None = None) -> list[Page]:
    return [parse_page(p, today) for p in _markdown_files(brain) if p.name.lower() != "readme.md"]


def stale_pages(pages: list[Page], today: date) -> list[tuple[Page, int]]:
    stale = []
    for page in pages:
        if page.last_checked is None or page.review_every_days is None:
            continue
        overdue = (today - (page.last_checked + timedelta(days=page.review_every_days))).days
        if overdue > 0:
            stale.append((page, overdue))
    return stale


def _link_targets(text: str) -> list[str]:
    text = _INLINE_CODE.sub("", _FENCE.sub("", text))
    targets = []
    for match in _LINK.finditer(text):
        target = match.group(1).strip().strip("<>").strip()
        if target and not target.lower().startswith(_SKIP):
            targets.append(target)
    return targets


def _link_path(holder: Path, target: str) -> Path:
    return holder.parent / unquote(target.split("#", 1)[0])


def broken_links(brain: Path) -> list[tuple[str, str]]:
    files = _markdown_files(brain) + _markdown_files(brain / "scorecard") + _markdown_files(brain / "upkeep")
    broken = []
    for holder in files:
        for target in _link_targets(_read(holder)):
            if not _link_path(holder, target).exists():
                broken.append((holder.relative_to(brain).as_posix(), target))
    return broken


def unmapped_pages(brain: Path, pages: list[Page]) -> list[str]:
    front = brain / "README.md"
    linked: set[str] = set()
    if front.is_file():
        for target in _link_targets(_read(front)):
            path = _link_path(front, target)
            if path.parent.resolve() == brain.resolve():
                linked.add(path.name.lower())
    return [p.name for p in pages if p.name.lower() not in linked]


def unknowns(pages: list[Page]) -> list[tuple[str, str]]:
    found = []
    for page in pages:
        inside = False
        for line in page.body.split("\n"):
            stripped = line.strip()
            if stripped.startswith("#"):
                inside = stripped.lstrip("#").strip().lower() == UNKNOWNS_HEADING
            elif inside and stripped.startswith("- ") and stripped[2:].strip():
                found.append((page.name, stripped[2:].strip()))
    return found


def open_gaps(brain: Path) -> list[str]:
    path = brain / "upkeep" / "gaps.md"
    if not path.is_file():
        return []
    return [line.strip()[5:].strip() for line in _read(path).split("\n")
            if line.strip().startswith("- [ ]") and line.strip()[5:].strip()]


def answer_key(brain: Path) -> list[dict]:
    path = brain / "scorecard" / "answer-key.md"
    if not path.is_file():
        return []
    entries: list[dict] = []
    current: dict | None = None
    for line in _read(path).split("\n"):
        stripped = line.strip()
        heading = re.fullmatch(r"##\s+Q(\d+)", stripped)
        if heading:
            current = {"number": int(heading.group(1)), "kind": "", "question": "",
                       "expected": "", "page": "", "checked": ""}
            entries.append(current)
        elif current is not None and stripped.startswith("- "):
            key, sep, value = stripped[2:].partition(":")
            key = key.strip().lower()
            if sep and key in current and key != "number":
                current[key] = value.strip()
    return entries


def write_questions(brain: Path) -> Path:
    lines = ["# Scorecard questions", "",
             "Made from `answer-key.md` by `python _tools/brain_check.py --questions`.",
             "Do not edit by hand: change the answer key and run that again.", ""]
    lines += [f"{e['number']}. {e['question']}" for e in answer_key(brain)]
    path = brain / "scorecard" / "questions.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def latest_scorecard(brain: Path) -> tuple[str, str] | None:
    results = _markdown_files(brain / "scorecard" / "results")
    if not results:
        return None
    newest = results[-1]
    for line in _read(newest).split("\n"):
        if line.strip().startswith("**Score:**"):
            return newest.stem, line.strip()
    return newest.stem, "no score line found"


def _section(title: str, items: list[str]) -> list[str]:
    return [f"## {title}", ""] + (items or ["None."]) + [""]


def build_report(brain: Path, today: date) -> str:
    pages = load_pages(brain, today)
    stale = stale_pages(pages, today)
    with_problems = [p for p in pages if p.problems]
    links = broken_links(brain)
    unmapped = unmapped_pages(brain, pages)
    missing = unknowns(pages)
    gaps = open_gaps(brain)
    key = answer_key(brain)
    unchecked = sum(1 for e in key if not e["checked"].lower().startswith("yes"))
    result = latest_scorecard(brain)

    score = f"{result[0]}, {result[1]}" if result else "never run"
    answers = f"{unchecked} of {len(key)} answers not yet checked" if key else "no answer key yet"
    pages_with_unknowns = len({name for name, _ in missing})

    out = [f"# Brain check, {today.isoformat()}", ""]
    out += _section("Summary", [
        f"- Pages: {len(pages)}",
        f"- Past their review date: {len(stale)}",
        f"- With header problems: {len(with_problems)}",
        f"- Broken links: {len(links)}",
        f"- Missing from the front page: {len(unmapped)}",
        f"- Not in the brain yet: {len(missing)} items on {pages_with_unknowns} pages",
        f"- Open gaps: {len(gaps)}",
        f"- Scorecard: {score}; {answers}",
    ])
    out += _section("Pages past their review date", [
        f"- {p.name}: last checked {p.last_checked}, review every {p.review_every_days} days, "
        f"{days} days overdue" for p, days in sorted(stale, key=lambda s: -s[1])])
    out += _section("Header problems", [
        f"- {p.name}: {problem}" for p in with_problems for problem in p.problems])
    out += _section("Broken links", [f"- {holder}: {target}" for holder, target in links])
    out += _section("Pages missing from the front page", [f"- {name}" for name in unmapped])
    out += _section("Not in the brain yet", [f"- {name}: {item}" for name, item in missing])
    out += _section("Open gaps", [f"- {gap}" for gap in gaps])
    out += _section("Scorecard", [f"- Latest result: {score}", f"- Answer key: {answers}"])
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a company brain and print a report.")
    parser.add_argument("--brain", type=Path, default=None, help="brain folder (default: the one above _tools)")
    parser.add_argument("--today", type=date.fromisoformat, default=None, help="date to check against, YYYY-MM-DD")
    parser.add_argument("--write", action="store_true", help="also save the report to upkeep/reports/")
    parser.add_argument("--questions", action="store_true", help="rewrite scorecard/questions.md and stop")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    brain = args.brain if args.brain is not None else default_brain()
    if not brain.is_dir():
        print(f"No brain folder at {brain}")
        return 2

    if args.questions:
        path = write_questions(brain)
        print(f"Wrote {len(answer_key(brain))} questions to {path}")
        return 0

    today = args.today or date.today()
    report = build_report(brain, today)
    print(report)
    if args.write:
        path = brain / "upkeep" / "reports" / f"{today.isoformat()}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(report, encoding="utf-8", newline="\n")
        print(f"Saved to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
