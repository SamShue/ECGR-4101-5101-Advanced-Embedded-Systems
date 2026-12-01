#!/usr/bin/env bash
# Builds Exam 1: the standard copy, the large-print copy, and the solutions
# guide.
set -euo pipefail
cd "$(dirname "$0")"

for f in exam1 exam1_large_print exam1_solutions; do
    echo "Building ${f}..."
    latexmk -pdf -interaction=nonstopmode -halt-on-error "${f}.tex" >/dev/null
done
echo "Done."
