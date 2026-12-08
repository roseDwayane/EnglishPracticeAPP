#!/usr/bin/env bash
# Knowledge System on-save validator wrapper.
#
# Used as a Claude Code PostToolUse hook for Write|Edit on .md files in
# 20_Knowledge/. The hook event is delivered as JSON on stdin; we extract
# tool_input.file_path and call validate.py.
#
# Hook contract:
#   - Exit 0 = no errors (warnings allowed)
#   - Exit 1 = errors found (Claude Code will surface them)
#   - Exit 2 = invocation problem (e.g. file not in 20_Knowledge/)
#
# Behavior:
#   - Skips files outside 20_Knowledge/
#   - Skips files in 00-Templates/ (placeholders)
#   - Validates everything else, reports errors to stderr
#
# Manual usage:
#   echo '{"tool_input":{"file_path":"/path/to/card.md"}}' | ./on-save-validate.sh
#   ./on-save-validate.sh /path/to/card.md           # direct path

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VALIDATE_PY="$SCRIPT_DIR/validate.py"

if [[ ! -x "$VALIDATE_PY" ]]; then
    echo "ERROR: validate.py not executable at $VALIDATE_PY" >&2
    exit 2
fi

# 1. Try direct path argument first
FILE_PATH="${1:-}"

# 2. If no arg, try parsing JSON from stdin (Claude Code hook style)
if [[ -z "$FILE_PATH" ]]; then
    if [[ -t 0 ]]; then
        echo "Usage: $0 <path>  OR  echo '{...hook event...}' | $0" >&2
        exit 2
    fi
    FILE_PATH=$(python3 -c "
import json, sys
try:
    d = json.load(sys.stdin)
    print(d.get('tool_input', {}).get('file_path', ''))
except Exception:
    pass
")
fi

if [[ -z "$FILE_PATH" ]]; then
    # no file extracted — silently no-op (e.g. hook fired on a non-file tool)
    exit 0
fi

# 3. Skip files outside 20_Knowledge/
if [[ ! "$FILE_PATH" == *"/20_Knowledge/"* ]]; then
    exit 0
fi

# 4. Skip templates (placeholders, will fail validation by design)
if [[ "$FILE_PATH" == *"/20_Knowledge/00-Templates/"* ]]; then
    exit 0
fi

# 5. Skip non-markdown
if [[ "$FILE_PATH" != *.md ]]; then
    exit 0
fi

# 6. Run validator
python3 "$VALIDATE_PY" "$FILE_PATH"
EXIT_CODE=$?

# Translate exit code: pass through 0/1; collapse 2 → 1 (validator config issue)
if [[ $EXIT_CODE -eq 2 ]]; then
    exit 1
fi
exit $EXIT_CODE
