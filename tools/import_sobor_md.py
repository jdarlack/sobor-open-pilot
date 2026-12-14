#!/usr/bin/env python3
"""Import a SOBOR OPEN working file (md/TDnn.md, `::: para` format) into the
repository layout: one paragraph or note per line, one file per language.

usage: python3 tools/import_sobor_md.py SOURCE.md texts/<series>/<slug>/
"""
import re
import sys
from pathlib import Path

src, dest = Path(sys.argv[1]), Path(sys.argv[2])
dest.mkdir(parents=True, exist_ok=True)
text = src.read_text(encoding="utf-8")

body, _, notes = text.partition("\n## Author's notes")
paras = re.findall(r"^::: para (\S+) (¶\S+)(?: k=(\w))?\n(.*?)\n:::\s*$", body, re.S | re.M)

old, new, en, struct = [], [], [], ["id\tpara\tkind"]
for pid, num, kind, content in paras:
    parts = [p.strip() for p in re.split(r"^---$", content, flags=re.M)]
    if len(parts) != 3:
        sys.exit(f"{pid}: expected 3 parts, found {len(parts)}")
    for lst, p in zip((old, new, en), parts):
        lst.append(f"[{pid}] " + " ".join(p.split("\n")))
    struct.append(f"{pid}\t{num.lstrip('¶')}\t{ {'T': 'title', 'V': 'verse'}.get(kind, 'prose') }")

auth, _, rest = notes.partition("\n## Translator's notes")
tr, _, var = rest.partition("\n## Variant notes")
a_old, a_new, a_en = [], [], []
blocks = [b.strip() for b in re.split(r"\n\s*\n", auth) if b.strip()]
for i in range(0, len(blocks), 3):
    a_old.append(blocks[i]); a_new.append(blocks[i + 1]); a_en.append(blocks[i + 2])
tnotes = [" ".join(b.split()) for b in re.split(r"\n\s*\n", tr) if b.strip().startswith("[T")]
vnotes = [" ".join(b.split()) for b in re.split(r"\n\s*\n", var) if b.strip().startswith("[V")]

def write(name, lines):
    (dest / name).write_text("\n".join(lines) + "\n", encoding="utf-8")

write("ru-1918.md", old); write("ru-modern.md", new); write("en.md", en)
write("notes-ru-1918.md", a_old); write("notes-ru-modern.md", a_new)
write("notes-en.md", a_en + tnotes + vnotes)
write("structure.tsv", struct)
print(f"{len(paras)} paragraphs, {len(a_en)} author's notes, {len(tnotes)} T-notes, {len(vnotes)} V-notes")
