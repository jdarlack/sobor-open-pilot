# SOBOR OPEN — open translations

Experimental English translations of Sergei Bulgakov using artificial intelligence, published as open drafts for public correction.

**Read:** https://jdarlack.github.io/sobor-open-pilot/

| Text | Files |
|---|---|
| “Mozart and Salieri,” from *Quiet Thoughts* (*Тихія думы*, 1918), pp. 63–70 | [`texts/tikhie-dumy/04-mozart-and-salieri/`](texts/tikhie-dumy/04-mozart-and-salieri/) |

Translated originally by Claude Opus 5.5, revised by Claude Fable 5.2, and edited by James M. Darlack. SOBOR OPEN, Irvine, California.

## Help improve the translation

Comments and corrections are welcome from anyone. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [conventions](CONVENTIONS.md). In short: open the reading site, hover over a paragraph, and choose *Comment* or *Suggest an edit*.

## How the repository is arranged

```
texts/<series>/<text>/
  ru-1918.md        Russian as printed in 1918 (pre-reform spelling)
  ru-modern.md      the same in modern spelling
  en.md             English translation
  notes-*.md        author's notes (all three columns); translator's and variant notes (English file)
  structure.tsv     paragraph numbers and kinds (title, prose, verse)
  meta.txt          title, credits, source
tools/
  build.py          builds the reading site into site/ (run by GitHub Actions on every accepted change)
  check.py          checks that every paragraph keeps its number (run on every proposed change)
  import_sobor_md.py  imports a SOBOR OPEN working file (md/TDnn.md) into this layout
```

Each line of a text file is one paragraph, so a proposed change shows exactly which paragraph and which words it touches, and the full history of every paragraph is kept.

## License

CC BY-NC-SA 4.0 — see [LICENSE.md](LICENSE.md).
