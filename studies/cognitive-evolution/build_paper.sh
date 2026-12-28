#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
mkdir -p .build
paper_pdf_engine="${PAPER_PDF_ENGINE:-tectonic}"
pandoc PAPER.md --from markdown+tex_math_dollars+autolink_bare_uris --standalone \
  --lua-filter=pdf_links.lua \
  --include-in-header=pdf_header.tex \
  --pdf-engine="$paper_pdf_engine" \
  -V documentclass=article -V fontsize=10pt -V papersize=a4 \
  -V geometry:margin=20mm \
  -V mainfont='DejaVu Serif' \
  -V CJKmainfont='Noto Serif CJK KR' \
  -V colorlinks=true -V linkcolor=blue -V urlcolor=blue \
  -V linestretch=1.10 \
  --resource-path=. \
  -o PAPER.pdf
