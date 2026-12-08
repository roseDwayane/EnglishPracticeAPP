---
name: templates_summary
description: 內嵌備份——當使用者的 20_Knowledge/00-Templates/ 不可達時，用這份摘要作為 fallback
---

# Knowledge Templates (Fallback Summary)

This is a compact fallback. The authoritative source is the user's `20_Knowledge/00-Templates/`. Use this file only when those templates can't be read.

---

## Point — `00-Templates/point.md`

```yaml
---
schema_version: "1.0"
id: P_draft_{Slug}     # promote will replace with P{NN}_{Name}
type: point
name: "{Full canonical name}"
description: "{one-sentence claim — used as subtitle}"

# Three-layer tags
asjc: []                 # Scopus ASJC 4-digit codes
asjc_label: []
cpc: []                  # CPC patent codes
cpc_label: []
tags: []

# Domain
domain: []               # AI / Neuroscience / Math / ...
field: []                # NLP / CV / BCI / ...

# Lifecycle
status: draft
created: YYYY-MM-DD
updated: YYYY-MM-DD

# Bilateral relations (Dataview source)
parent:
parts: []
depends_on: []
caused_by: []
causes: []

# Cross-layer
related_lines: []
related_planes: []
related_body: []

# Point-specific
source: ""               # citation key
year:
claim_type: methodological  # theoretical | empirical | methodological | conceptual

# Bridge-added (non-breaking)
provenance:
  session_id: ""
  source_files: []
  generated_at: YYYY-MM-DD
source_session: ""
---

# {Full Name (canonical phrasing)}

> **核心主張**：{one-sentence assertion}

## 來源
- 作者：
- 年份：
- 出處：
- citation key: ``

## 目的
{1-2 sentences: what problem does this concept answer?}

## 核心主張（展開）
{3-5 sentences expanding the subtitle}

## 方法
{3-5 sentences: how it works}

## 發現
{Specific results, numbers, comparisons}

## 啟發
- **被啟發**：[[P_draft_X]] — {how}
- **啟發了**：[[P_draft_Y]] — {how}
```

Six fields are the **minimum**: 來源 / 目的 / 核心主張 / 方法 / 發現 / 啟發. If a field cannot be filled from sources, write `(待補)` rather than leaving blank.

---

## Line — three sub-templates

### Evolution `00-Templates/line_evolution.md`

For multi-step evolutionary lineages. Only escalate to standalone card when ≥3 paragraphs of unpacking in step6.

```yaml
---
id: E_draft_{ChainTopic}
type: line
relation_type: evolution
endpoints: []            # P cards in chronological order
---
```

Body sections: 完整鏈條 / 每一步的機制 / 反例與例外 / 對 Cary 的意義.

### Debate `00-Templates/line_debate.md`

For controversies with ≥2 named sides.

```yaml
---
id: D_draft_{Topic}
type: line
relation_type: debate
endpoints: []            # P cards on each side
---
```

Body sections: 爭論軸 / 兩派主張(/三派) / 證據對比 / 解套提案 / 對 Cary 的意義.

### Analogy `00-Templates/line_analogy.md`

For structural isomorphisms across domains.

```yaml
---
id: A_draft_{Topic}
type: line
relation_type: analogy
endpoints: []            # P cards mapped across domains
---
```

Body sections: 結構映射表 / 為什麼是同構 / 映射的極限 / 對 Cary 的意義.

---

## Frontmatter patches (no standalone card)

For causal / hierarchy / dependency / bibliographic relations that don't warrant a card.

Output to `lines/frontmatter_patches.md`:

```markdown
- `P_draft_X` ← `caused_by`: `[P_draft_Y]`  (source: canvas edge "label")
- `P_draft_X` ← `parent`: `P_draft_Z`  (source: step6 §...)
```

---

## Plane — `00-Templates/plane.md`

One per theme.

```yaml
---
id: F_draft_T{N}_{ThemeSlug}
type: plane
member_points: []        # P cards in this theme
adjacent_planes: []      # neighbor Planes
---
```

**5 diagnostic questions** (脊椎):

1. **解決什麼問題？** — theme overview
2. **核心概念有哪些？** — list member P cards
3. **概念之間關係？** — point to relevant Lines
4. **常用方法？** — Dominant Methods segment
5. **常見錯誤？** — step7 GAPs (verbatim, no invention)

Plus: 升格 / 降格判斷, 與其他 Plane 的關係.

---

## Body — `00-Templates/body_prescriptive.md`

One per session (the user's research plan).

```yaml
---
id: B_draft_{topic_slug}
type: body
body_role: prescriptive   # NOT descriptive
modules: []               # F cards
feedback_loops: []
based_on: []              # descriptive Body if any
---
```

**7 diagnostic questions**:

1. **計畫核心目標（主觀）** — step8 RQ1 framing
2. **主要工作項** — step8 IN scope, conceptual framework
3. **前置/後置（時程）** — step8 Timeframe
4. **每階段 I/O** — step9 Contributions
5. **階段間互相影響** — step8 Risk Assessment cross-phase dependencies
6. **回饋循環** — step8 Mitigation + step9 success criteria
7. **解決什麼真實問題？** — step9 Motivation + step8 journal audience

Plus: 風險與替代路徑 (verbatim from step8 Risk Table), 連到的 Outputs (step8 publication targets).

---

## Hard rules across all templates

1. `status: draft` always — promote flow flips it to `wip`.
2. `provenance:` and `source_session:` are **mandatory** for bridge output.
3. Never use P{NN} numbers in draft — use `P_draft_{slug}`.
4. When a field has no source: write `(待補)`, not blank, not invented content.
5. Cross-references use Obsidian wikilink `[[P_draft_X]]` so promotion can rewrite to `[[P{NN}_X]]`.
