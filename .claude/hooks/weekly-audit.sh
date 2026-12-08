#!/usr/bin/env bash
# Knowledge System weekly audit wrapper.
#
# Triggered by scheduled-tasks (or manually) once a week. Runs audit.py and
# writes a report to .claude/hooks/audit-reports/<YYYY-MM-DD>.md.
#
# Manual usage:
#   ./weekly-audit.sh           # default: write report, brief stdout summary
#   ./weekly-audit.sh --stdout  # also print full report to stdout

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AUDIT_PY="$SCRIPT_DIR/audit.py"

if [[ ! -x "$AUDIT_PY" ]]; then
    echo "ERROR: audit.py not executable at $AUDIT_PY" >&2
    exit 2
fi

python3 "$AUDIT_PY" "$@"
