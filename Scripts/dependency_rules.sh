#!/usr/bin/env bash
# Onion rule: the domain layer (value types + engines) imports Foundation only.
# Persistence models under App/Models/Persistence are adapters and are exempt.
set -euo pipefail
cd "$(dirname "$0")/.."

status=0
files=$(find App/Models App/Services/Engines -name '*.swift' -not -path 'App/Models/Persistence/*')
for f in $files; do
  bad=$(grep -nE '^[[:space:]]*(@testable[[:space:]]+)?import[[:space:]]+' "$f" | grep -vE 'import[[:space:]]+Foundation[[:space:]]*$' || true)
  if [ -n "$bad" ]; then
    echo "✗ $f imports more than Foundation:"
    echo "$bad" | sed 's/^/    /'
    status=1
  fi
done

if [ $status -eq 0 ]; then
  echo "✓ domain layer imports Foundation only ($(echo "$files" | wc -l | tr -d ' ') files)"
fi
exit $status
