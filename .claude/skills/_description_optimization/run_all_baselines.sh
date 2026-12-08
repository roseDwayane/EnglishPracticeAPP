#!/bin/bash
# Run baseline trigger eval for all 8 skills.
# Outputs JSON per skill into baseline_results/.
set -e
cd /Users/kyc/PythonProject/SCHOLAR/.claude/skills/skill-creator
OUT=/Users/kyc/PythonProject/SCHOLAR/.claude/skills/_description_optimization/baseline_results
mkdir -p "$OUT"

SKILLS=(implement implement-decompose implement-userstory implement-architect implement-ddd implement-sdlc implement-devops implement-agile)

for s in "${SKILLS[@]}"; do
  echo "==== Evaluating $s ===="
  python3 -m scripts.run_eval \
    --eval-set /Users/kyc/PythonProject/SCHOLAR/.claude/skills/_description_optimization/eval_sets/$s.json \
    --skill-path /Users/kyc/PythonProject/SCHOLAR/.claude/skills/$s \
    --num-workers 8 --runs-per-query 2 \
    > "$OUT/$s.json" 2>/dev/null
  python3 -c "
import json
d = json.load(open('$OUT/$s.json'))
s_pass = sum(1 for r in d['results'] if r['should_trigger'] and r['trigger_rate'] >= 0.5)
s_tot = sum(1 for r in d['results'] if r['should_trigger'])
n_pass = sum(1 for r in d['results'] if not r['should_trigger'] and r['trigger_rate'] < 0.5)
n_tot = sum(1 for r in d['results'] if not r['should_trigger'])
print(f'  $s: should-trigger {s_pass}/{s_tot}, should-not-trigger {n_pass}/{n_tot}')
"
done
echo ""
echo "===== ALL BASELINE EVALS COMPLETE ====="
