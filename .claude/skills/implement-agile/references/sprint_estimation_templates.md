# Sprint Estimation Templates

How to translate INVEST scores into sprint allocation + when to use story points vs t-shirt sizes. Load this in Phase B.

## INVEST → Sprint mapping

The mapping from INVEST S (Small) score to sprint count:

| INVEST S score | Estimated sprints | Action |
|---|---|---|
| 5 | < 1 sprint (fits with other stories) | Combine with 1-2 other small stories in same sprint |
| 4 | 1 sprint | Standalone sprint allocation |
| 3 | 1-2 sprints | Single sprint OR split into 2 if natural seam exists |
| 2 | 2+ sprints | MUST escalate to Use Case (per Step 1 rule); allocate UC sub-stories |
| 1 | 3+ sprints | MUST escalate; large UC; treat as mini-project |
| 0 | not estimable | Story is wrong; re-write in Step 1 before scheduling |

If you encounter S ≤ 2 stories that didn't get UC-decomposed in Step 1, that's a Step 1 gap — flag it in `_unsupported_claims.md`.

## Story point methods (when to use which)

### Method 1 — INVEST scores only (RECOMMENDED for L0/L1)

Just use INVEST S as the rough estimate (see table above). Pro: data already exists. Con: less precision.

### Method 2 — Story points (modified Fibonacci)

Assign 1 / 2 / 3 / 5 / 8 / 13 / 21 points per story. Anchor on a known story:
- 1 point = "trivial 1-day task"
- 3 points = "comfortable sprint half"
- 8 points = "full sprint"
- 13 = "split before doing"

Pro: more precision than INVEST S. Con: requires baseline calibration (typically Sprint 1 establishes the velocity).

### Method 3 — T-shirt sizes (for very-high-level estimates)

XS / S / M / L / XL. Use when you have very rough information (e.g., assessing a backlog of 30+ stories). Refine to story points before scheduling.

### Method 4 — Planning Poker

Team members each estimate independently, discuss divergences, re-estimate. Reduces anchoring bias.

For single-developer L0 projects, skip planning poker; just use INVEST S directly.

## Sprint length

Default: **2 weeks**. Don't deviate without specific justification.

Reasons to consider shorter (1 week):
- Highly experimental / pivot-heavy projects
- Need rapid feedback from stakeholders
- Continuous deployment culture already in place

Reasons to consider longer (3-4 weeks):
- Almost never. Long sprints hide failure modes.

## Velocity calibration

For first-time teams or first-time projects:

- **Sprint 1**: don't predict velocity; just commit to a small set of stories
- **Sprint 2**: use Sprint 1's actual completed points as velocity prediction
- **Sprint 3+**: rolling average of last 2-3 sprints

If velocity drops > 20% sprint-over-sprint twice → process or scope problem, not estimation problem.

## Worked example — SAPL-EEG (from Step 0/1)

8 user stories + 4 UCs (each UC decomposes to ~4 sub-stories) = ~24 schedulable units.

If average story is S=3-4 → 1 sprint each → 24 sprints raw.

But parallelization is possible:
- Stories with no dependencies can run in parallel within same sprint (subject to team size)
- For single dev: pure serial = 24 sprints = 48 weeks ≈ 12 months ✓ matches Step 0 timeline

For 2-dev team: ~12-15 sprints with smart sequencing.

Cite this in `step6_sprint_plan.md` as the rationale for the sprint count.

## Anti-patterns

- **Estimating in hours**: hours are deceptively precise; use story points or sprint counts
- **Pad estimates for safety**: that's gaming the system; instead, calibrate velocity honestly
- **Ignoring INVEST in favor of "I feel like this is 5 points"**: INVEST exists exactly to give an evidence-based estimate
- **Setting velocity targets before measuring**: velocity is descriptive, not prescriptive
