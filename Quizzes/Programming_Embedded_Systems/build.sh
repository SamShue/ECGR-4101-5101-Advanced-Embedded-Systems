#!/usr/bin/env bash
# Builds Quiz 2 (Programming Embedded Systems): the standard copy, the
# large-print copy, and the solutions guide.
set -euo pipefail
cd "$(dirname "$0")"

for f in quiz_programming_embedded_systems quiz_programming_embedded_systems_large_print quiz_programming_embedded_systems_solutions; do
    echo "Building ${f}..."
    latexmk -pdf -interaction=nonstopmode -halt-on-error "${f}.tex" >/dev/null
done
echo "Done."
