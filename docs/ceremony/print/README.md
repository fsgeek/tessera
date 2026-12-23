# Printing a ceremony sheet

Long lines inside command blocks wrap with a `↪` mark instead of being cut off; nothing in the sheet's text changes.

```
pandoc docs/ceremony/release-REHEARSAL-SHEET.md -o rehearsal.pdf --pdf-engine=xelatex \
  -H docs/ceremony/print/wrap.tex -V geometry:margin=2cm -V fontsize=10pt \
  -V monofont="DejaVu Sans Mono" -V mainfont="DejaVu Serif"
```

A `↪` line continues the line above: type it on the same line, with a single space where the break is.

**For a filled sheet, use `render-sheet.sh`.** It renders with `wrap.tex` and the right fonts, then refuses to write the PDF unless
every code line, inline command and hash is found in it.
