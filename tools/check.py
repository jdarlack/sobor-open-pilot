#!/usr/bin/env python3
"""Check the text files before building: every line of a text file must
begin with a paragraph number listed in structure.tsv, every paragraph must
appear exactly once in each language, and the note markers in the English
must have notes.  Run on every proposed change (GitHub Actions)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []
for d in sorted((ROOT / "texts").glob("*/*")):
    if not (d / "structure.tsv").exists():
        continue
    ids = [l.split("\t")[0] for l in (d / "structure.tsv").read_text(encoding="utf-8").splitlines()[1:]]
    for stem in ("ru-1918", "ru-modern", "en"):
        f = d / f"{stem}.md"
        seen = []
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            m = re.match(r"\[([^\]]+)\] ", line)
            if not m:
                errors.append(f"{f.relative_to(ROOT)}:{n}: line does not begin with a paragraph number like [td04-r005]")
                continue
            seen.append(m.group(1))
        for pid in ids:
            c = seen.count(pid)
            if c != 1:
                errors.append(f"{f.relative_to(ROOT)}: paragraph [{pid}] appears {c} times (should be once)")
        for pid in set(seen) - set(ids):
            errors.append(f"{f.relative_to(ROOT)}: unknown paragraph number [{pid}]")
    en = (d / "en.md").read_text(encoding="utf-8")
    notes = (d / "notes-en.md").read_text(encoding="utf-8")
    have = set(re.findall(r"^\[([^\]]+)\]", notes, re.M))
    for ref in sorted(set(re.findall(r"\[(T\d+|V\d+)\]", en))):
        if ref not in have:
            errors.append(f"{d.relative_to(ROOT)}/en.md: note marker [{ref}] has no note in notes-en.md")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("all text files are in order")
