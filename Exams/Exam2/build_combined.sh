#!/usr/bin/env bash
# Builds each version of Exam 2 and merges them (A, then B) into one collated
# PDF for printing. Large-print copies (exam2_large_print.tex) are built
# separately with latexmk and are not part of the combined PDF.
set -euo pipefail
cd "$(dirname "$0")"

EXAM="exam2"
VERSIONS=(versionA versionB)
OUT="${EXAM}_combined.pdf"

pdfs=()
for v in "${VERSIONS[@]}"; do
    echo "Building ${v}..."
    latexmk -pdf -interaction=nonstopmode -halt-on-error -cd "${v}/${EXAM}.tex" >/dev/null
    pdfs+=("${v}/${EXAM}.pdf")
done

echo "Merging into ${OUT}..."
pdfunite "${pdfs[@]}" "${OUT}"
echo "Done: ${OUT}"
