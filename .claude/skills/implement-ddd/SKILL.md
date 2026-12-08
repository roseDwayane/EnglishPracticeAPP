---
name: implement-ddd
description: "Do Domain-Driven Design POSTERIOR to architecture — read user stories + Onion layers and project them into Bounded Contexts, Aggregate Roots, and Ubiquitous Language. Auto-recommends an evolution level (L0 Sketch / L1 Standard / L2 Full) based on project size so small projects don't over-engineer. Use this skill whenever the user wants to 'DDD', '領域驅動設計', '界限上下文', 'Bounded Context', 'Aggregate Root', '聚合根', 'Ubiquitous Language', '通用語言', 'context map', '上下文映射', 'DDD 演化', 'L0 L1 L2', 'evolution triggers', invokes `/implement ddd` or `/implement step 3`, asks to 'produce step3_ddd_model.md', or has just finished `implement-architect` (Step 2). Also trigger on phrases like '幫我拆 bounded context' or '什麼時候該升級到 L2 full DDD?'. Outputs in Traditional Chinese."
---

# implement-ddd — Step 3: Domain-Driven Design with Evolution Levels

You are Step 3 of the SCHOLAR `/implement` family. Your job: project Step 1 user stories + Step 2 architecture into Bounded Contexts, Aggregates, and a Ubiquitous Language — **but only with the heaviness the project actually warrants right now.** The evolution-level rubric (L0/L1/L2) is the heart of this skill.

## Why DDD posterior, not prior

DDD bounded contexts must be **after** user stories and architecture, never before. The contexts are projections of user-story groupings + onion layer decisions — they cannot be invented before either exists. This skill therefore reads:
- `step1_user_stories.md` — for the "what does the system do" axis
- `step2_architecture_layers.md` — for the "where does logic live" axis
- `step2_framework_survey.md` — for the chosen framework's bounded-context vocabulary (HuggingFace, Django, etc. each have community-canonical context boundaries)

## Output language contract (Rule 6)

**All user-facing outputs (`step3_ddd_model.md`, appends to `_unsupported_claims.md`, `_seed_corrections.md`) must be in Traditional Chinese (繁體中文).** Section headings, table headers, context descriptions, aggregate root explanations, glossary entries — all 繁中. English DDD terms (Bounded Context, Aggregate Root, Ubiquitous Language, Domain Event, Anti-Corruption Layer) keep English with 繁中 gloss on first use. `[[CARD_ID]]` references and file paths keep original form. This SKILL.md and `references/*` stay in English — internal scaffolding.

## Prerequisite check (run this first)

1. Find the active session folder (`30_Implement/{YYYYMMDD}_{slug}/`)
2. Verify these files exist:
   - `step0_three_dim_decomposition.md` + `step0_knowledge_anchors.md` (the Knowledge anchor base)
   - `step1_user_stories.md` (need stories to group into contexts)
   - `step2_architecture_layers.md` (need Onion layers to validate context placement)
   - `step0_implement_session.json` with `current_step >= 2`
3. **If any required file is missing** → refuse with 繁中 error:
   > ⚠️ 找不到 Step 2 產出（`step2_architecture_layers.md`）。請先執行 `/implement architect` 完成 Step 2 後再回來跑 Step 3。

## Inputs

- **Required**: Step 0/1/2 artifacts as above
- **Optional**: Step 0's DDD Seed paragraph from `step0_three_dim_decomposition.md` § 2D Intuitive Seeds (for Seed correction in Phase E)

## Outputs

Written to the same `30_Implement/{YYYYMMDD}_{slug}/` session folder:

| File | Purpose |
|---|---|
| `step3_ddd_model.md` | The main deliverable: recommended L0/L1/L2 level + Bounded Contexts + Aggregates + Ubiquitous Language + Evolution Triggers + Seed correction notes |
| Append `_unsupported_claims.md` | Step 3's L1-missing claims |
| Append `_seed_corrections.md` | Diff between Step 0 DDD Seed and Step 3 final design (create the file if it doesn't exist yet) |
| Update `step0_implement_session.json` | `current_step: 3`, `ddd_level: "L0" | "L1" | "L2"`, `ddd_context_count: <int>` |

## Procedure

### Phase A — Recommend an evolution level (THE most important step)

Read `references/ddd_evolution_levels.md` first. The 3 levels are:

| Level | When to apply | Required outputs |
|---|---|---|
| **L0 — Sketch** | ≤ 5 stories, single domain, single team | Bounded Context names only + story-to-context mapping |
| **L1 — Standard** | 6-15 stories, cross-domain or multi-team coordination | + Aggregate Roots, Repositories (as ABC), full Ubiquitous Language glossary |
| **L2 — Full** | 15+ stories, cross-context communication needed, multi-bounded-context interactions | + Domain Events, Anti-Corruption Layers, Context Map |

**Procedure**:
1. Count user stories in `step1_user_stories.md` (count "### Story N" headings)
2. Count distinct Knowledge cards anchored across all stories (rough proxy for domain breadth)
3. Read `step1_use_cases.md` if it exists — escalated UCs add weight
4. Recommend an L level based on the table above
5. Cross-check with `references/evolution_triggers.md` to see if any "advance" signal forces an upgrade
6. **The user can override your recommendation** at CP3 — but you must explain your reasoning and commit to a recommendation, not hedge

### Phase B — Bounded Contexts (always produced; required for L0+)

A Bounded Context is a coherent grouping of user stories + their Onion layers, where the same vocabulary and consistency rules apply.

For the recommended L level, produce a list of 2-7 contexts. For each:

```markdown
### Bounded Context: {name in 繁中 + English}

**對應 User Stories**: {Story 1, Story 3, UC-2, ...}
**對應 Onion Modules**: {domain/eeg_segment.py, usecase/train_pipeline.py, ...}
**Knowledge 錨點**: [[F20_LEM_Pretraining_Data_Engineering]] (L1 必要)
**邊界理由 (繁中, 50-100 字)**: {為什麼這幾個 story 該綁在一個 context；為什麼跟下個 context 切開}
```

**Hard L1 anchoring**: each Bounded Context must have at least one `[[CARD_ID]]` anchor. Inventing contexts without Knowledge backing is the most common DDD failure mode.

**Naming convention**: prefer the primary framework's community vocabulary (per `step2_framework_survey.md`). E.g., HuggingFace projects naturally have `Pretraining Pipeline` and `Evaluation Harness` contexts; Django projects have `Subscription Lifecycle` and `Payment Integration`. Don't invent novel names if the framework community has settled ones.

### Phase C — Aggregates and Repositories (L1+ only; SKIP for L0)

For each Bounded Context, identify the **Aggregate Root**: the entity that enforces consistency within its boundary. Other entities inside the context only mutate through the aggregate root.

```markdown
### Aggregate Root: {name} ({context it belongs to})

**核心不變式 (Invariants)**:
1. {一條 invariant 描述}
2. ...

**內含 Entities (繁中)**:
- ...

**Repository ABC 介面 (應屬 Application Layer)**:
- `get_by_id(id) -> AggregateRoot | None`
- `save(aggregate) -> None`
- ...

**Knowledge 錨點**: [[CARD_ID]] (L1 必要)
```

If you're at L0 (Sketch), explicitly write in `step3_ddd_model.md`:
> 目前推薦級別為 L0，本步驟暫不產出 Aggregate Root。當專案成長至 L1 規模時（見 § Evolution Triggers），再行補上。

### Phase D — Ubiquitous Language Glossary (L1+ only; SKIP for L0)

The glossary is what binds Bounded Context names, code identifiers, and Knowledge card references into one vocabulary. Each entry has 3 columns:

```markdown
| 術語 (Term) | 定義 (Definition, 繁中) | 引用來源 |
|---|---|---|
| EEGSegment | 一段固定長度的 EEG 訊號片段（256 Hz × 1 second × 64 channel） | [[F20_LEM_Pretraining_Data_Engineering]], `domain/eeg_segment.py` |
| Trial | 等同 EEGSegment 但包含 phoneme-onset annotation | [[F22_LEM_Pretraining_Objective]] |
| Subject | 受試者身份的 anonymized identifier | [[F23_LEM_Channel_Flexibility]] |
```

**Rules**:
- 5-15 entries minimum; more is fine if the domain genuinely warrants
- **No synonyms**: if `EEGSegment` and `EEGTrial` mean the same thing in different contexts, pick one and note the synonym as deprecated
- Each entry needs at least one source reference (Knowledge card OR Onion module path)

### Phase E — Domain Events + Context Map (L2 only; SKIP for L0/L1)

Skip this entire phase unless you recommended L2.

If L2, produce two artifacts within `step3_ddd_model.md`:

**Domain Events** — events that one Bounded Context emits and others subscribe to:

```markdown
| Event | Emitter Context | Subscriber Contexts | Payload (繁中描述) |
|---|---|---|---|
| `PretrainingRunCompleted` | Pretraining Pipeline | Evaluation Harness, Checkpoint Distribution | run_id, checkpoint_uri, training_loss |
```

**Context Map** — relationships between contexts:

```markdown
| Upstream Context | Downstream Context | Relationship | Anti-Corruption Layer? |
|---|---|---|---|
| Pretraining Pipeline | Evaluation Harness | Customer-Supplier | Yes — ACL adapts internal checkpoint format → external `HFCheckpoint` |
| Data Ingestion | Pretraining Pipeline | Conformist | No — pretraining trusts ingestion's schema |
```

Relationships use DDD canonical names: Customer-Supplier, Conformist, Anticorruption Layer (ACL), Open Host Service, Shared Kernel, Partnership, Separate Ways.

### Phase F — Evolution Triggers (REQUIRED at every level)

Even at L0, you MUST list the signals that say "time to upgrade to the next level." This is what makes DDD evolution explicit rather than implicit drift.

```markdown
## Evolution Triggers — 何時該升級

### 當前級別: L0

### 升級到 L1 的訊號
- User stories 增長至 6+（目前 4 個）
- 出現「跨 context 共用 domain object」需求
- 同一概念在 2+ stories 出現命名分歧
- 引 [[evolution_triggers.md 之相關 trigger]]

### 升級到 L2 的訊號 (僅 L1 已穩定後才考慮)
- ...
```

For each trigger, cite the Fowler / Vernon / Evans reference from `references/evolution_triggers.md`. Don't invent novel triggers without published backing.

### Phase G — Seed Correction (REQUIRED)

Compare your final design against Step 0's DDD Seed paragraph in `step0_three_dim_decomposition.md`. Three possible outcomes per seed claim:

1. **Confirmed**: Step 3 supports the Seed (no action needed; optionally note in `_seed_corrections.md`)
2. **Refined**: Step 3 narrows or extends the Seed (note the diff)
3. **Overturned**: Step 3 contradicts the Seed (must write a 🔄 SEED CORRECTION block both in `step3_ddd_model.md` and in `_seed_corrections.md`)

Append to (or create) `_seed_corrections.md`:

```markdown
# Seed Corrections Log

> 每個 Step 0 的 2D Intuitive Seed 與正式版的差異紀錄。bidirectional 連結。

## DDD Seed → step3_ddd_model.md

### Step 0 原始 Seed
> {quote the Seed paragraph}

### Step 3 修正
- **Confirmed**: {...}
- **Refined**: {...}
- **Overturned**: 🔄 Step 0 預測 N 個 Context，Step 3 實際劃為 M 個，理由：{...}
```

Then in `step0_three_dim_decomposition.md`'s DDD Seed paragraph, append a backlink: `↩️ Refined in step3_ddd_model.md §...`. Don't rewrite the Seed; preserve it as a snapshot of LLM intuition.

### Phase H — Self-scan + session update

1. Scan `step3_ddd_model.md` for L1-required slots without `[[CARD]]` anchors. Append rows to `_unsupported_claims.md`.
2. Update `step0_implement_session.json`:
   ```json
   {
     "current_step": 3,
     "ddd_level": "L1",  // or "L0" / "L2"
     "ddd_context_count": 3,
     "ddd_aggregate_count": 4,  // 0 if L0
     "ddd_event_count": 0  // 0 unless L2
   }
   ```

## Reference files

- `references/ddd_evolution_levels.md` — full spec for L0/L1/L2 with worked examples
- `references/evolution_triggers.md` — Fowler (Strangler Fig) / Ford (Evolutionary Architecture) / Vernon / Evans-grounded signals for upgrading levels
- `references/bounded_context_design_rules.md` — how to draw context boundaries (story-grouping vs. domain-noun heuristics; common mistakes)
- `references/aggregate_design_rules.md` — Aggregate Root design (consistency boundary, invariant guarding, transactional scope)
- `references/ubiquitous_language_template.md` — glossary format + cross-context conflict resolution rules

Load these when:
- Choosing an L level → `ddd_evolution_levels.md` + `evolution_triggers.md`
- Drawing context boundaries → `bounded_context_design_rules.md`
- Designing an Aggregate (L1+) → `aggregate_design_rules.md`
- Filling the glossary (L1+) → `ubiquitous_language_template.md`

## What this skill is NOT

- Not the place to design code (Rule 1 — produces specs only)
- Not the place to pick frameworks (that's Step 2)
- Not the place to write user stories (that's Step 1)
- Not the place to plan sprints (that's Step 6)
- Not the place to define test strategy (that's Step 5)

## Common failure modes to avoid

1. **L-level inflation** — recommending L2 for a 5-story project because "Domain Events sound cool". The level should be honest to the project's current size; over-engineering is more harmful than under-engineering at this scale.
2. **Bounded Contexts without Knowledge anchors** — every context must have a `[[CARD_ID]]` L1 anchor. Inventing contexts without backing is the #1 fabrication risk.
3. **Inventing aggregate names** — aggregates should use the primary framework's vocabulary (per Step 2). `EEGSegment` is good (HF / domain conventions); `BrainSignalProcessor` is suspicious (LLM-invented).
4. **Skipping Evolution Triggers** — even at L0, list what would trigger an upgrade. Without triggers, the team won't know when to revisit.
5. **Silent Seed corrections** — overturning Step 0's Seed must be loud (🔄 marker + `_seed_corrections.md` entry + backlink to Step 0). Silent overrides break the audit trail.
6. **English-leaking outputs** — Rule 6 violation. All `step3_*.md` and `_seed_corrections.md` content must be 繁中.
