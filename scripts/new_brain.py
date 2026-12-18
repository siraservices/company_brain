"""Set up a new company brain from the template.

    python new_brain.py --out "C:\\path\\to\\Company Folder" --company "Acme" --owner "Pat Lee"
    python new_brain.py --out "C:\\path\\to\\Demo Folder" --sample

Creates <out>/00_Brain, plus CLAUDE.md and AGENTS.md in <out> when they are not
already there. It never overwrites a brain or an existing CLAUDE.md / AGENTS.md.
With --sample it copies the filled-in fictional company instead of the empty template.
Standard library only.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ROOT_FILES = ("CLAUDE.md", "AGENTS.md")
SKIP = {"desktop.ini", "__pycache__", ".DS_Store", "Thumbs.db"}
TEXT = {".md", ".txt"}


def _fill(text: str, values: dict[str, str]) -> str:
    for placeholder, value in values.items():
        text = text.replace(placeholder, value)
    return text


def _copy_tree(source: Path, target: Path, values: dict[str, str]) -> None:
    target.mkdir(parents=True, exist_ok=True)
    for item in sorted(source.iterdir()):
        if item.name in SKIP:
            continue
        if item.is_dir():
            _copy_tree(item, target / item.name, values)
        elif item.suffix.lower() in TEXT:
            text = item.read_text(encoding="utf-8-sig")
            (target / item.name).write_text(_fill(text, values), encoding="utf-8", newline="\n")
        else:
            shutil.copyfile(item, target / item.name)


def stale_date(today: date) -> date:
    """The date the sample uses for its one overdue page: 125 days before setup."""
    return today - timedelta(days=125)


def _values(company: str, owner: str, today: date, sample: bool) -> dict[str, str]:
    # The sample keeps its own names. Its dates are placeholders so a copy made
    # in any month looks current, with one page deliberately past its review date.
    dates = {"{{DATE}}": today.isoformat(), "{{STALE_DATE}}": stale_date(today).isoformat()}
    if sample:
        return dates
    return {"{{COMPANY}}": company, "{{OWNER}}": owner, **dates}


def root_file_text(name: str, company: str, owner: str, today: date, sample: bool = False) -> str:
    source = SKILL / ("sample" if sample else "template") / "root-files" / f"{name}.txt"
    return _fill(source.read_text(encoding="utf-8-sig"), _values(company, owner, today, sample))


def create(out: Path, company: str, owner: str, today: date, sample: bool = False) -> Path:
    """Create <out>/00_Brain and return its path. Raises FileExistsError if it is already there."""
    brain = out / "00_Brain"
    if brain.exists():
        raise FileExistsError(f"{brain} already exists. Nothing was changed.")
    source = SKILL / ("sample" if sample else "template")
    values = _values(company, owner, today, sample)

    _copy_tree(source / "00_Brain", brain, values)
    # The checker always comes from the template, so there is one master copy.
    tools = brain / "_tools"
    tools.mkdir(exist_ok=True)
    shutil.copyfile(SKILL / "template" / "00_Brain" / "_tools" / "brain_check.py",
                    tools / "brain_check.py")

    for name in ROOT_FILES:
        target = out / name
        if not target.exists():
            target.write_text(root_file_text(name, company, owner, today, sample),
                              encoding="utf-8", newline="\n")
    return brain


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Set up a new company brain from the template.")
    parser.add_argument("--out", type=Path, required=True, help="the company folder; 00_Brain is created inside it")
    parser.add_argument("--company", default="", help="company name as it should appear on the pages")
    parser.add_argument("--owner", default="", help="the person who owns the pages")
    parser.add_argument("--sample", action="store_true", help="copy the filled-in fictional company instead")
    parser.add_argument("--today", type=date.fromisoformat, default=None, help="setup date, YYYY-MM-DD")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    if not args.sample and not (args.company.strip() and args.owner.strip()):
        print("Give --company and --owner, or use --sample.")
        return 2

    today = args.today or date.today()
    kept = [name for name in ROOT_FILES if (args.out / name).exists()]
    try:
        brain = create(args.out, args.company, args.owner, today, args.sample)
    except FileExistsError as error:
        print(error)
        return 1

    print(f"Created {brain}")
    for name in ROOT_FILES:
        if name not in kept:
            print(f"Wrote {args.out / name}")
    for name in kept:
        print(f"\n{name} already exists and was left alone. Add these lines to it:\n")
        print(root_file_text(name, args.company, args.owner, today, args.sample))
    return 0


if __name__ == "__main__":
    sys.exit(main())
