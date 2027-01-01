#!/bin/sh
# Run the issue template check and its tests with nothing installed by hand: a private virtual environment in
# .venv gets PyYAML from scripts/requirements.txt, pinned by hash, as the workflow does.
# Usage: sh scripts/check.sh    exit 0: all good
set -e
cd "$(dirname "$0")/.."
if [ ! -x .venv/bin/python ] || ! .venv/bin/python -c 'import yaml' 2>/dev/null; then
  python3 -m venv .venv
  .venv/bin/python -m pip install --quiet --disable-pip-version-check --require-hashes -r scripts/requirements.txt
fi
.venv/bin/python scripts/check_issue_templates.py
.venv/bin/python scripts/test_check_issue_templates.py
