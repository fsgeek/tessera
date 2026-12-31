#!/usr/bin/env bash
# Render a filled sheet to PDF and refuse it unless every code line, inline command and hash is on the page.
#   bash docs/ceremony/print/render-sheet.sh SHEET.filled.md      -> SHEET.filled.pdf beside it
# Twice (2026-12-17, 2026-12-23) a plain pandoc render cut long lines at the page edge, hashes included, with no warning.
set -euo pipefail
# A person has to use this sheet, so somebody must have simply read it first (2026-12-27: two faults that three reviews missed). A page in
# docs/tourists/ must name this sheet's revision, e.g. "Sheet revision r12", or say --no-tourist and give the reason in the ceremony notes.
if [ "${2:-}" != --no-tourist ]; then
  REV=$(grep -oE '^Sheet revision r[0-9]+' "$1" | head -1); D=$(dirname "$(realpath "$0")")/../../tourists
  [ -n "$REV" ] && grep -rqwF -- "$REV" "$D" || { echo "no tourist has read '${REV:-this sheet}': see docs/tourists/README.md" >&2; exit 1; }
fi
IN=$(realpath "$1"); OUT=${IN%.md}.pdf; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
# No hyphenation in code (a printed hyphen would look like part of the value); break-long.lua lets long values wrap instead.
WRAP=$(dirname "$(realpath "$0")")/wrap.tex
pandoc "$IN" -o "$T/o.pdf" --pdf-engine=xelatex -H "$WRAP" --highlight-style=monochrome -V geometry:margin=0.7in \
  -V fontsize=10pt -V mainfont="DejaVu Serif" -V monofont="DejaVu Sans Mono" -V monofontoptions=HyphenChar=None --lua-filter "${WRAP%/*}/break-long.lua"
pdftotext "$T/o.pdf" "$T/o.txt"
python3 -I - "$IN" "$T/o.txt" <<'P'
import re, sys
md = open(sys.argv[1], encoding="utf-8").read(); txt = open(sys.argv[2], encoding="utf-8").read()
txt = re.sub(r"\n\d+\s*\f", "\n", txt)                    # page numbers
body = md.split("---\n", 2)[2] if md.startswith("---\n") else md
n = lambda x: re.sub(r"[\s\u21aa\u230b]+", "", x)          # ignore white space and the wrap marks
flat = n(txt); code, prose, inside = [], [], False
for l in body.split("\n"):
    if l.startswith("```"): inside = not inside
    elif inside: code += [l] if l.strip() else []
    else: prose.append(l)
inline = re.findall(r"`([^`]+)`", "\n".join(prose))
hexes = set(re.findall(r"\b[0-9a-f]{40,64}\b|[0-9a-f]{8}(?: [0-9a-f]{8}){7}", md))
bad = [x for x in code + inline + sorted(hexes) if n(x) not in flat]
bad += ["%s appears fewer times than in the source" % c for c in "→…–" if txt.count(c) < body.count(c)]
print("%d code lines, %d inline, %d hashes; missing: %d" % (len(code), len(inline), len(hexes), len(bad)))
for b in bad: print("  MISSING", b)
sys.exit(bool(bad))
P
cp "$T/o.pdf" "$OUT"; echo "wrote $OUT ($(pdfinfo "$OUT" | sed -n 's/^Pages: *//p') pages)"
