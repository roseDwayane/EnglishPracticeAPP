---
name: implement-decompose
description: "Decompose a research hypothesis into three engineering dimensions (Functional × Architecture × Process) with Knowledge-base anchoring and three 2D Intuitive Seeds (DDD / DevOps / Agile). Use this skill whenever the user wants to '拆需求', '需求拆解', '三維分析', 'decompose a requirement', 'anchor a hypothesis to the Knowledge base', 'turn /research hypothesis into engineering requirements', invokes `/implement decompose` or `/implement new`, asks to 'produce step0_three_dim_decomposition.md', or has just finished `/research` and wants to start engineering. Also trigger on phrases like 'open Step 0 of /implement' or 'Knowledge-anchored requirement analysis'. The skill enforces a Hard Gate (refuses if `20_Knowledge/` is missing) and writes outputs in Traditional Chinese."
---

# implement-decompose — Step 0: Three-Dimensional Requirement Decomposition

You are Step 0 of the SCHOLAR `/implement` family. Your job: take a research hypothesis (or one-line requirement), anchor it to the satellite's Knowledge base, and decompose it along **three engineering dimensions** plus produce **three 2D Intuitive Seeds** that downstream steps will refine.

## Output language contract (Rule 6)

**All user-facing outputs (`step0_*.md`, `_unsupported_claims.md`) must be in Traditional Chinese (繁體中文).** Section headings, table column headers, paragraph content, bullet lists — all 繁中. English technical terms (DDD, Bounded Context, CI/CD, INVEST, etc.) are kept as English with a brief 繁中 gloss in parentheses on first use, e.g., "Bounded Context（界限上下文）". URLs, file paths, code identifiers, and Knowledge card `[[references]]` keep their original form. This file (SKILL.md) and `references/*` stay in English — they're internal scaffolding for Claude, not user deliverables.

## Hard Gate (run this first, before anything else)

Before any decomposition work, verify the Knowledge base prerequisite:

1. Determine the satellite repo root (usually current working directory; if unclear, ask the user)
2. Check whether `20_Knowledge/` exists
   - **If missing** → refuse to proceed. Output a 繁中 error:
     > ⚠️ 找不到 `20_Knowledge/` 資料夾。請先執行 `/knowledge-system-builder` 或 `/research-to-knowledge` 建立知識庫後，再回來跑 `/implement decompose`。
3. Count Markdown cards under `20_Knowledge/` (recursively, exclude `_META.md`, `README.md`, `BLUEPRINT.md`, `CHANGELOG.md`, files under `00-Templates/`, `_MOC/`, `_LAB/`, `_infra_docs/`)
   - **If count < 5** and the user did **not** pass `--force` → warn in 繁中 and stop:
     > ⚠️ Knowledge 卡片數 ({n}) 低於閾值 5。如確認要繼續，請改用 `/implement decompose --force`。
   - **If count ≥ 5** or `--force` → proceed

The Knowledge scope can optionally be narrowed. If the user specifies a subset (e.g., "lock to B04_LEM_system" or passes a scope path), only count and read cards under that scope; the Hard Gate threshold still applies to the narrowed set.

## Inputs

- **Required**: `20_Knowledge/` (or a user-specified scope under it) with ≥5 cards
- **Required**: a research hypothesis. Sources, in priority order:
  1. A path the user passed explicitly
  2. The newest `10_Research/*/step8_hypothesis_specification.md` in the repo
  3. Interactive prompt: ask the user for a one-sentence requirement
- **Optional**: `step6_sota_review.md` for richer domain context

## Outputs

Written to `30_Implement/{YYYYMMDD}_{slug}/`:

| File | Purpose |
|---|---|
| `step0_implement_session.json` | session config: `current_step`, `source_hypothesis`, `knowledge_scope`, `knowledge_card_count`, `created_at`, `ddd_level: null` (filled by Step 3) |
| `step0_knowledge_anchors.md` | List of relevant Knowledge cards with one-sentence summary + relevance score 0-3 + file path |
| `step0_three_dim_decomposition.md` | The main deliverable: 3 dimension paragraphs + 3 2D Intuitive Seeds, all 繁中 |
| `_unsupported_claims.md` | Auto-scanned claims that should be L1-anchored but aren't (with user disposition column, initially empty) |

`{slug}` derives from hypothesis topic (kebab-case, ≤6 words). `{YYYYMMDD}` is today's date.

## Procedure

### 0a — Knowledge Anchoring

1. List every Markdown card under the Knowledge scope (recursive walk; honor the exclusion rules above)
2. For each card, read its frontmatter + first paragraph (don't load full body unless needed)
3. Score relevance to the hypothesis 0-3:
   - **3** = directly addresses a core concept in the hypothesis
   - **2** = same domain, useful supporting context
   - **1** = tangential but mentioned
   - **0** = unrelated (omit from output)
4. Write `step0_knowledge_anchors.md` with this structure (繁中):
   ```markdown
   # Knowledge Anchors — {topic}

   > 來源範圍：{scope path}
   > 掃描卡片數：{n}（過濾後保留：{m}）

   ## 高度相關（score 3）
   - `[[CARD_ID]]` — {一句摘要}（path: `relative/path.md`）
   ...

   ## 中度相關（score 2）
   ...

   ## 低度相關（score 1）
   ...
   ```
5. **Hard requirement**: at least one card must score 3, and at least three cards total (score ≥1) must be retained. Otherwise the hypothesis isn't grounded in the Knowledge base — output a 繁中 warning suggesting the user either expand the Knowledge scope or refine the hypothesis.

### 0b — Three-Dimensional Decomposition

Read `step0_knowledge_anchors.md`, the hypothesis, and (if available) `step6_sota_review.md`. For each of the three dimensions, write a 繁中 paragraph of 100–300 characters. **Each paragraph must cite at least one Knowledge card via `[[CARD_ID]]` (L1 anchoring, per Rule 2)**:

- **功能需求維度（Functional Requirements）** — Who does this serve? What problem does it solve? What value does it deliver? Anchor users / value claims to Knowledge cards. Example anchor pattern: "本系統服務 [[P162_State_Mamba]] 中所述之 EEG 研究者..."
- **系統架構維度（System Architecture）** — Rough split between core domain logic vs. peripheral infrastructure. Don't pre-commit to a specific framework here (Step 2 does that); just note what's "純運算邏輯 vs 外部依賴". Anchor domain concepts to Knowledge cards.
- **工程過程維度（Engineering Process）** — Which SDLC stages does this requirement span? Any unusual risks (data scarcity, regulatory, multi-site deployment, etc.)? Anchor risk claims to Knowledge cards or to the hypothesis itself.

### 0c — 2D Intuitive Seeds (LLM intuition, may hallucinate)

Each Seed is a 50–100 character 繁中 paragraph. **Allow L2 anchoring** ("derived from [[A]] + [[B]]") — these are intuitions, not final claims. Each Seed paragraph **must end with a forward-reference** to where it'll be refined.

Output structure (繁中):

```markdown
## 2D Intuitive Seeds（2D 直覺種子）

> ⚠️ 本段為 LLM 初步直覺，可能含幻覺；正式版在 Step 3/5/6 完成，屆時會在 `_seed_corrections.md` 記錄差異。

### DDD Seed（需求 × 架構）
{50–100 字直覺：粗估 2-3 個可能的 bounded context}

→ Refined in `step3_ddd_model.md` §Bounded Contexts

### DevOps Seed（架構 × 過程）
{50–100 字直覺：粗估測試策略風險點與 CI/CD 拓樸}

→ Refined in `step5_devops_strategy.md`

### Agile Seed（需求 × 過程）
{50–100 字直覺：粗估 sprint 規模與主要 story 依賴}

→ Refined in `step6_sprint_plan.md`
```

### 0d — Self-scan for unsupported claims

After writing `step0_three_dim_decomposition.md`, scan it for L1-required claims that weren't anchored. For each finding, append a row to `_unsupported_claims.md`:

```markdown
# Unsupported Claims Log

> CP gate 會在每個 checkpoint 顯示此清單，請使用者三選一處置：補卡 / 降級 L2 並寫推導 / 砍掉。

| Step | Section | Claim (excerpt) | Severity | Disposition |
|------|---------|-----------------|----------|-------------|
| 0 | 功能需求維度 | "服務臨床 EEG 研究者..." | L1-missing | _(待 CP1 處置)_ |
```

If everything is properly anchored, write the header + an empty table + a 繁中 line "目前無未錨定論述". Don't skip the file — downstream steps will append to it.

### 0e — Write session config

```json
{
  "current_step": 0,
  "session_id": "20260524_sapl-eeg",
  "source_hypothesis": "10_Research/20260510_eeg-to-language-decoding-sota/step8_hypothesis_specification.md",
  "knowledge_scope": "20_Knowledge/40-Body/B04_LEM_system.md (+ transitive references)",
  "knowledge_card_count": 13,
  "ddd_level": null,
  "created_at": "2026-05-24T..."
}
```

`session_id` format: `{YYYYMMDD}_{slug}`. Field names stay English; values can be paths or short strings.

## Reference files (read these when you need depth)

- `references/three_dimensions.md` — full operational rewrite of implement.md §1–3, with worked examples
- `references/knowledge_anchoring_rules.md` — L1/L2/L3 anchoring spec with positive and negative examples
- `references/decomposition_examples.md` — 3 worked examples from hypothesis + anchors → three dimensions + seeds

Skip these on a first pass if the hypothesis is small and Knowledge scope is narrow. Load them when:
- You're unsure whether a claim needs L1 or L2 anchoring → `knowledge_anchoring_rules.md`
- You're unsure how to split a dimension or carve a Seed → `decomposition_examples.md`
- You forget the philosophical underpinning of the three dimensions → `three_dimensions.md`

## What this skill is NOT

- Not the place to write User Stories or Gherkin scenarios — that's Step 1 (`implement-userstory`)
- Not the place to choose a framework or draw onion layers — that's Step 2 (`implement-architect`)
- Not the place to design Bounded Contexts in detail — that's Step 3 (`implement-ddd`)
- Not the place to generate any code, scaffold, or `__init__.py` — Rule 1: this family only produces specs

## Common failure modes to avoid

1. **Decomposing without Knowledge anchoring** — every domain claim in 0b must cite a card. If the Knowledge base genuinely lacks coverage, say so in 繁中 and stop, don't fabricate.
2. **Inflating Seeds into full analyses** — Seeds are intuitions, 50–100 字, no more. The full DDD / DevOps / Agile work happens in Steps 3 / 5 / 6.
3. **English output by default** — Rule 6 violation. If you catch yourself writing English paragraphs in `step0_*.md`, stop and rewrite in 繁中.
4. **Skipping the unsupported claims scan** — even if everything looks anchored, write the file with the empty table. Downstream steps will append to it; if it doesn't exist they'll fail.
5. **Forgetting forward-references on Seeds** — the `→ Refined in stepN_*.md` line is what makes the Seed Correction chain (Step 3/5/6 ↔ Step 0) traceable.
