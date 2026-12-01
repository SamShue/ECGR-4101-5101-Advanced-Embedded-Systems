#!/usr/bin/env bash
# Builds Quiz 1 (Architecture): the standard copy, the large-print copy, and
# the solutions guide.
set -euo pipefail
cd "$(dirname "$0")"

for f in quiz_architecture quiz_architecture_large_print quiz_architecture_solutions; do
    echo "Building ${f}..."
    latexmk -pdf -interaction=nonstopmode -halt-on-error "${f}.tex" >/dev/null
done
echo "Done."
