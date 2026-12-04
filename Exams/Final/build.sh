#!/usr/bin/env bash
# Builds each version of the Final Exam and merges them (A, then B) into one
# collated PDF for printing.
set -euo pipefail
cd "$(dirname "$0")"

EXAM="final"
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
