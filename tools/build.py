#!/usr/bin/env python3
"""Build the reading site from texts/ into site/.  Standard library only.

    python3 tools/build.py            # writes site/
Repository name for the edit links comes from $GITHUB_REPOSITORY
(set automatically on GitHub Actions); default jdarlack/sobor-open-pilot.
"""
import html
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlencode

ROOT = Path(__file__).resolve().parent.parent
TEXTS, SITE = ROOT / "texts", ROOT / "site"
REPO = os.environ.get("GITHUB_REPOSITORY", "jdarlack/sobor-open-pilot")
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")
GH = f"https://github.com/{REPO}"

LANGS = [  # file stem, column label, html lang
    ("ru-1918", "Russian (1918, pre-reform spelling)", "ru"),
    ("ru-modern", "Russian (modern spelling)", "ru"),
    ("en", "English", "en"),
]


def version():
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cI"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout.strip()
        if out:
            return out
    except Exception:
        pass
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_meta(d):
    meta = {}
    for line in (d / "meta.txt").read_text(encoding="utf-8").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta


def read_lines(path):
    """[id] text  ->  ordered dict id -> text"""
    out = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\[([^\]]+)\]\s?(.*)$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def inline(s, slug):
    s = html.escape(s, quote=False)
    s = re.sub(r"\{(\d+)\}", r'<span class="pg" title="page \1 of the 1918 book">\1</span>', s)
    s = re.sub(r"⟪(.+?)⟫", r'<span class="sp">\1</span>', s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"\[(T\d+|V\d+|O\d+|\d+)\](?!\s*\[p\.)",
               lambda m: f'<sup class="nref"><a href="#n-{m.group(1)}">{m.group(1)}</a></sup>', s)
    return s


def para_html(text, slug, kind):
    if kind == "verse" or text.startswith("&gt; ") or text.startswith("> "):
        text = re.sub(r"^>\s*", "", text)
        return '<div class="verse">' + "<br>".join(inline(x, slug) for x in text.split(" / ")) + "</div>"
    return "<p>" + inline(text, slug) + "</p>"


def issue_link(title, fields):
    q = {"template": "suggestion.yml", "title": title}
    q.update(fields)
    return f"{GH}/issues/new?" + urlencode(q, quote_via=quote)


CSS = """
:root{--ink:#1d1d1b;--muted:#6b6b66;--rule:#dcdad3;--bg:#fbfaf7;--accent:#3d3d3a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "Libertinus Serif","Linux Libertine","Iowan Old Style",Georgia,serif}
header.top{border-bottom:1px solid var(--rule);padding:2.2rem 1.5rem 1.4rem;text-align:center}
header.top .series{font:600 .78rem/1.2 "Libertinus Sans",system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
header.top h1{font-weight:500;font-size:2.1rem;margin:.5rem 0 .2rem}
header.top .ru{font-size:1.2rem;color:var(--muted)}
header.top .sub{font-style:italic;margin-top:.6rem}
header.top .credit{font-size:.9rem;color:var(--muted);margin-top:.4rem}
.wrap{max-width:1500px;margin:0 auto;padding:0 2.2rem}
.toolbar{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--rule);padding:.55rem 0;font:.85rem/1.4 "Libertinus Sans",system-ui,sans-serif;display:flex;gap:1.2rem;flex-wrap:wrap;align-items:center}
.toolbar label{cursor:pointer;white-space:nowrap}
.howto{font:.92rem/1.5 "Libertinus Sans",system-ui,sans-serif;background:#f1efe8;border:1px solid var(--rule);border-radius:6px;padding:.9rem 1.1rem;margin:1.2rem 0}
.howto summary{cursor:pointer;font-weight:600}
.row{display:grid;gap:2rem;padding:.9rem 0;border-bottom:1px solid #eceae3;position:relative}
.row:target{background:#fff7dc}
.cell p{margin:0}
.cell[lang=ru]{hyphens:auto}
.num{font:600 .75rem "Libertinus Sans",system-ui,sans-serif;color:var(--muted);position:absolute;left:-2rem;top:1.1rem;text-decoration:none}
.title-row .cell{font-size:1.3rem;text-align:center}
.verse{margin-left:1.6rem;font-size:.95em}
.pg{font:600 .68rem "Libertinus Sans",system-ui,sans-serif;color:#8a8780;border:1px solid var(--rule);border-radius:3px;padding:0 .25rem;margin:0 .2rem;vertical-align:.15em}
.sp{letter-spacing:.18em}
sup.nref{margin-left:.08em;font:600 .66rem "Libertinus Sans",system-ui,sans-serif;line-height:0}
sup.nref a{color:var(--accent);text-decoration:none}
.acts{font:.75rem "Libertinus Sans",system-ui,sans-serif;margin-top:.35rem;opacity:.25;transition:opacity .15s}
.row:hover .acts,.note:hover .acts,.acts:focus-within{opacity:1}
.acts a{color:var(--accent);margin-right:.9rem}
.colhead{font:600 .75rem "Libertinus Sans",system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);padding-top:1rem}
h2{font-weight:500;font-size:1.35rem;margin:2.5rem 0 .6rem;border-bottom:1px solid var(--rule);padding-bottom:.3rem}
h3{font:600 .8rem "Libertinus Sans",system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:1.6rem 0 .4rem}
.note{padding:.45rem 0;border-bottom:1px solid #eceae3;font-size:.92rem}
.note:target{background:#fff7dc}
.note b{font:600 .78rem "Libertinus Sans",system-ui,sans-serif;margin-right:.4rem}
footer{font:.82rem/1.5 "Libertinus Sans",system-ui,sans-serif;color:var(--muted);border-top:1px solid var(--rule);margin-top:3rem;padding:1.4rem 0 3rem}
footer a{color:var(--muted)}
.hide-0 .c0,.hide-1 .c1,.hide-2 .c2{display:none}
@media (max-width:800px){.row{grid-template-columns:1fr!important;gap:.6rem}.num{position:static}.colheads{display:none!important}}
"""

JS = """
const KEY='sobor-cols';const b=document.body;
function apply(){const n=[0,1,2].filter(i=>!b.classList.contains('hide-'+i)).length||1;
 document.querySelectorAll('.row,.colheads').forEach(r=>r.style.gridTemplateColumns='repeat('+n+',minmax(0,1fr))');}
let saved=null;try{saved=JSON.parse(localStorage.getItem(KEY))}catch(e){}
(saved||[false,true,false]).forEach((h,i)=>{if(h)b.classList.add('hide-'+i)});
document.querySelectorAll('input[data-col]').forEach(cb=>{const i=+cb.dataset.col;cb.checked=!b.classList.contains('hide-'+i);
 cb.addEventListener('change',()=>{b.classList.toggle('hide-'+i,!cb.checked);
  try{localStorage.setItem(KEY,JSON.stringify([0,1,2].map(j=>b.classList.contains('hide-'+j))))}catch(e){}apply();});});
apply();
"""


def build_text(d, ver):
    meta = read_meta(d)
    rel = d.relative_to(ROOT).as_posix()
    slug = d.name
    cols = {stem: read_lines(d / f"{stem}.md") for stem, _, _ in LANGS}
    struct = {}
    for line in (d / "structure.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        pid, num, kind = line.split("\t")
        struct[pid] = (num, kind)

    rows = []
    for pid, (num, kind) in struct.items():
        cells = []
        for i, (stem, label, lang) in enumerate(LANGS):
            t = cols[stem].get(pid, "")
            what = "translation" if stem == "en" else "transcription"
            acts = (f'<div class="acts"><a href="{GH}/edit/{BRANCH}/{rel}/{stem}.md" target="_blank" rel="noopener" '
                    f'title="Opens the file on GitHub. Find the line that begins [{pid}].">Suggest an edit</a>'
                    f'<a href="{issue_link(f"[{pid}] {meta["title"]} ({label})", {"paragraph": pid, "text": f"{rel}/{stem}.md", "kind": "Translation" if stem == "en" else "Russian transcription"})}" '
                    f'target="_blank" rel="noopener">Comment on this {what}</a></div>')
            cells.append(f'<div class="cell c{i}" lang="{lang}">{para_html(t, slug, kind)}{acts}</div>')
        numlink = f'<a class="num" href="#{pid}" title="{pid}">{"¶" + num if num != "–" else ""}</a>'
        cls = "row title-row" if kind == "title" else "row"
        rows.append(f'<section class="{cls}" id="{pid}">{numlink}{"".join(cells)}</section>')

    # notes
    notes_html = []
    en_notes = read_lines(d / "notes-en.md")
    groups = [("Author's notes", lambda k: k.isdigit()), ("Translator's notes", lambda k: k.startswith("T")),
              ("Variant notes", lambda k: k.startswith("V")), ("Orthography notes", lambda k: k.startswith("O"))]
    ru_notes = {stem: read_lines(d / f"notes-{stem}.md") for stem in ("ru-1918", "ru-modern")}
    for head, test in groups:
        keys = [k for k in en_notes if test(k)]
        if not keys:
            continue
        notes_html.append(f"<h3>{head}</h3>")
        for k in keys:
            variants = ""
            if k.isdigit():
                for stem, lab, lang in LANGS[:2]:
                    if k in ru_notes[stem]:
                        variants += f'<div class="c{LANGS.index((stem, lab, lang))}" lang="ru">{inline(ru_notes[stem][k], slug)}</div>'
            link = issue_link(f"[note {k}] {meta['title']}", {"paragraph": f"note {k}", "text": f"{rel}/notes-en.md", "kind": "Note"})
            notes_html.append(
                f'<div class="note" id="n-{k}"><b>[{k}]</b>{variants}<div class="c2" lang="en">{inline(en_notes[k], slug)}</div>'
                f'<div class="acts"><a href="{GH}/edit/{BRANCH}/{rel}/notes-en.md" target="_blank" rel="noopener">Suggest an edit</a>'
                f'<a href="{link}" target="_blank" rel="noopener">Comment on this note</a></div></div>')

    toolbar = "".join(f'<label><input type="checkbox" data-col="{i}" checked> {lab}</label>' for i, (_, lab, _) in enumerate(LANGS))
    heads = "".join(f'<div class="colhead c{i}">{lab}</div>' for i, (_, lab, _) in enumerate(LANGS))
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(meta['title'])} — {html.escape(meta['author'])} — SOBOR OPEN</title>
<style>{CSS}</style>
<script src="https://hypothes.is/embed.js" async></script>
</head><body>
<header class="top"><div class="series">SOBOR OPEN · {html.escape(meta['series'])}</div>
<h1>{html.escape(meta['title'])}</h1><div class="ru" lang="ru">{html.escape(meta['title_ru'])}</div>
<div class="sub">{html.escape(meta['author'])}. {html.escape(meta['subtitle'])}</div>
<div class="credit">{html.escape(meta['credit'])}</div></header>
<div class="wrap">
<div class="toolbar"><span>Show:</span>{toolbar}<a href="../../">All texts</a></div>
<details class="howto"><summary>How to suggest a correction</summary>
<p>This is an open draft. Readers are invited to improve the English translation and the Russian transcription.</p>
<ul>
<li><b>Comment</b> on a paragraph (hover over it): opens a short form on GitHub. Best for questions, doubts about a rendering, or proposals you would like discussed first.</li>
<li><b>Suggest an edit</b>: opens the file in GitHub's editor. Each line is one paragraph and begins with its number in brackets, e.g. <code>[td04-r005]</code>. Change the wording, keep the bracketed number, and choose “Propose changes.” The editor reviews every proposal before it is accepted.</li>
<li><b>Annotate</b> any phrase with <a href="https://web.hypothes.is/">Hypothesis</a>, using the panel at the right edge of the page.</li>
</ul>
<p>Commenting and editing on GitHub need a free GitHub account. Please read the <a href="{GH}/blob/{BRANCH}/CONTRIBUTING.md">contribution guide</a> and the <a href="{GH}/blob/{BRANCH}/CONVENTIONS.md">translation conventions</a> first. Contributions are published under the same license as the text.</p>
</details>
<div class="row colheads">{heads}</div>
{''.join(rows)}
<h2>Notes</h2>
{''.join(notes_html)}
<footer>
<p><b>Source.</b> <span lang="ru">{html.escape(meta['source'])}</span></p>
<p>SOBOR OPEN, Irvine, California. SOBOR OPEN uses artificial intelligence to unlock the riches of Russian philosophy and theology, making them openly accessible to English readers globally.</p>
<p>Translation and transcription licensed under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. The Russian text of 1918 is in the public domain.</p>
<p>Version {ver}. <a href="{GH}/commits/{BRANCH}/{rel}">History of changes</a> · <a href="{GH}/issues">Open discussions</a> · <a href="{GH}">Source on GitHub</a></p>
</footer></div>
<script>{JS}</script>
</body></html>"""
    out = SITE / d.relative_to(TEXTS)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    return meta, d.relative_to(TEXTS).as_posix()


def main():
    ver = version()
    entries = []
    for d in sorted(TEXTS.glob("*/*")):
        if (d / "meta.txt").exists():
            entries.append(build_text(d, ver))
    entries.sort(key=lambda e: (e[0]["series"], int(e[0].get("order", 0))))
    items, last = [], None
    for meta, rel in entries:
        if meta["series"] != last:
            items.append(f"<h2>{html.escape(meta['series'])}</h2>")
            last = meta["series"]
        items.append(f'<p><a href="{rel}/">{html.escape(meta["title"])}</a> · <span lang="ru">{html.escape(meta["title_ru"])}</span></p>')
    index = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SOBOR OPEN — open translations</title><style>{CSS}</style></head><body>
<header class="top"><div class="series">SOBOR OPEN</div><h1>Open translations</h1>
<div class="sub">Experimental translations of Russian philosophy and theology using artificial intelligence, open for public correction.</div></header>
<div class="wrap">{''.join(items)}
<footer><p>Licensed under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. Version {ver}. <a href="{GH}">Source on GitHub</a></p></footer></div></body></html>"""
    SITE.mkdir(exist_ok=True)
    (SITE / "index.html").write_text(index, encoding="utf-8")
    (SITE / ".nojekyll").write_text("")
    print(f"built {len(entries)} text(s) into {SITE}")


if __name__ == "__main__":
    main()
