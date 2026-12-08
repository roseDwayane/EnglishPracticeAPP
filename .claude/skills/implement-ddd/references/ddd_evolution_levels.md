# DDD Evolution Levels (L0 / L1 / L2)

The 3-level rubric that decides how heavy a DDD design to produce. Load this file in Phase A.

## Why levels at all?

DDD was created for large enterprise systems with multiple teams, long timelines, and complex business rules. Applying its full machinery (Aggregates, Events, ACLs, Context Maps) to a 5-story research script is **over-engineering** — it adds friction without value.

But under-engineering is also costly: by the time a project has 20 user stories, having no Bounded Contexts means the codebase has already fused into a ball of mud. The fix becomes expensive.

The L0/L1/L2 rubric makes this trade-off explicit and gives the user honest guidance on what fits their current scale.

## L0 — Sketch

**Apply when**:
- ≤ 5 user stories
- Single domain (e.g., just EEG decoding, no auth/billing/etc.)
- Single team (1-2 developers, no cross-team boundaries)
- Project lifespan ≤ 3 months
- "If we get it wrong, refactor cost is low"

**Required outputs**:
- 2-3 Bounded Context names (繁中 + English)
- For each context: which user stories belong here + Knowledge anchor

**NOT required**:
- Aggregate Roots — skip
- Ubiquitous Language glossary — skip (just use code identifiers)
- Domain Events — skip
- Context Map — skip

**Rationale**: at this scale, the boundaries themselves are the only structural insight worth capturing. Forcing aggregate design adds friction (need to define ABCs, write Repository interfaces) for which there's no payoff yet.

**Worked example**: a 4-story research script for EEG-to-text decoding.

```markdown
## Recommended level: L0

### Bounded Contexts (2)

#### Pretraining Pipeline (預訓練流水線)
- Stories: 1, 2
- Onion modules: domain/eeg_segment.py, usecase/pretrain.py
- Knowledge: [[F20_LEM_Pretraining_Data_Engineering]]
- 邊界理由: ...

#### Evaluation Harness (評估管線)
- Stories: 3, 4
- Onion modules: domain/metrics.py, usecase/evaluate.py
- Knowledge: [[F25_LEM_Evaluation_Benchmarking]]
- 邊界理由: ...

### Aggregates / Glossary / Events: 暫不產出（級別 L0）
```

## L1 — Standard

**Apply when**:
- 6-15 user stories
- 2-3 sub-domains (e.g., EEG + Text encoding + Evaluation)
- Multi-team coordination on the horizon
- Project lifespan 6-18 months
- "If we get it wrong, refactor is painful"

**Required outputs**:
- 3-5 Bounded Contexts (繁中 + English)
- Aggregate Roots per context, with invariants
- Repository ABCs (defined in Application Layer per Step 2)
- Full Ubiquitous Language glossary (5-15 entries)

**NOT required**:
- Domain Events — skip unless 2+ contexts need to react to changes asynchronously
- Anti-Corruption Layers — skip unless integrating with legacy external systems
- Context Map — skip; will emerge from L2 if needed

**Worked example**: SAPL-EEG (8 user stories + 4 escalated UCs from M2 eval-0).

```markdown
## Recommended level: L1

### Bounded Contexts (3)

#### Pretraining Pipeline (預訓練流水線)
- Stories: 1, 2, 8 + UC-1, UC-2, UC-8
- Aggregate Roots: PretrainingRun, CorpusUnification
- Glossary: EEGSegment, PhonemeOnset, GRLSchedule, ...

#### Channel-Flex Adapter (通道彈性適配)
- Stories: 3
- Aggregate Roots: ChannelAdapter
- Glossary: ...

#### Evaluation Harness (評估管線)
- Stories: 4, 5, 6, 7 + UC-6
- Aggregate Roots: EvaluationRun, CheckpointArtifact
- Glossary: ...

### Ubiquitous Language (12 entries)
{table with Term / Definition / Source}

### Aggregate Roots (5)
{full Aggregate Root specs}
```

## L2 — Full

**Apply when**:
- 15+ user stories
- 4+ sub-domains, several interacting asynchronously
- Multi-team, multi-codebase coordination
- Project lifespan 18+ months
- "If we get it wrong, refactor is prohibitively expensive"

**Required outputs (in addition to L1)**:
- Domain Events between contexts
- Anti-Corruption Layers where contexts integrate with external/legacy systems
- Context Map with DDD-canonical relationships

**Worked example**: MegaProject business operations integration (5 subsystems × 6 stories from M2 eval-1).

```markdown
## Recommended level: L2

### Bounded Contexts (6)
Subscription Lifecycle / Payment Integration / Inventory Sync / Payroll Compliance / Audit Engine / Notification Hub

### Aggregates per context: ... (10+ aggregates total)
### Ubiquitous Language: 25+ entries
### Domain Events: {table of 8+ events with emitter/subscriber/payload}
### Context Map:
| Upstream | Downstream | Relationship | ACL? |
| Subscription Lifecycle | Audit Engine | Customer-Supplier | No |
| Inventory Sync | Payroll Compliance | Anti-Corruption Layer | Yes (legacy WMS bridge) |
| ...
```

## Cross-level comparison summary

| Aspect | L0 | L1 | L2 |
|---|---|---|---|
| Story count threshold | ≤ 5 | 6-15 | 15+ |
| Bounded Contexts | 2-3 names only | 3-5 with details | 5-7+ |
| Aggregate Roots | ❌ | ✅ per context | ✅ per context |
| Ubiquitous Language | ❌ | ✅ 5-15 entries | ✅ 15-30+ entries |
| Domain Events | ❌ | ❌ | ✅ |
| Context Map | ❌ | ❌ | ✅ |
| Anti-Corruption Layer | ❌ | ❌ | ✅ when needed |
| Time to produce | < 1 hour | 2-4 hours | 4-8 hours |

## Decision algorithm (Phase A pseudocode)

```
n_stories = count("### Story" in step1_user_stories.md)
n_ucs = count("## Use Case" in step1_use_cases.md) if exists else 0
total_units = n_stories + n_ucs

if total_units <= 5:
    rec = L0
elif total_units <= 15:
    rec = L1
else:
    rec = L2

# Check evolution_triggers.md for override signals
if any_advance_trigger(step0_through_step2):
    rec = upgrade(rec)
```

The recommendation is **opinionated, not mechanical** — write 2-3 sentences in Phase A explaining the choice, and at CP3 the user can override.

## When NOT to use this rubric

This rubric applies to **engineering projects with deliverables**. It does NOT apply to:

- Pure research scripts (notebooks for one-off analysis) — no DDD at all is fine
- Tiny CLI tools (<200 LOC) — no DDD needed
- One-off data migrations — no DDD needed

For those, skip Step 3 entirely. The `/implement` family is designed for projects where DDD has positive ROI; if the project is too small to benefit, say so explicitly.
