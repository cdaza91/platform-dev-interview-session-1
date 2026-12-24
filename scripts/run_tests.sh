#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -f .venv/bin/activate ]]; then
  # shellcheck disable=SC1091
  . .venv/bin/activate
fi

python -m pytest part-a/tests -v
python -m pytest part-b/tests -v
python -m pytest interviewer/part-b-reference/tests -v
