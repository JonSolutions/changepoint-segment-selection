#!/usr/bin/env bash
# Reference solution: replace the buggy engine module with the correct
# implementation. Runs in the agent's own environment container as the
# oracle stand-in.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp "$SCRIPT_DIR/reference_engine.py" /app/changepoints/engine.py
echo "reference engine installed at /app/changepoints/engine.py"
