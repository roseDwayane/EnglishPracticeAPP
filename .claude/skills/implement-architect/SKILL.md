---
name: implement-architect
description: "Design the system architecture by FIRST surveying real frameworks via WebSearch (top-5 verified URLs), THEN mapping the chosen primary framework to Onion / Clean Architecture's 4 layers with dependency-rule check and Unplug Test. Use this skill whenever the user wants to '系統架構', '架構設計', '洋蔥架構', 'Onion Architecture', 'Clean Architecture', 'framework survey', '框架對齊', '依賴法則', '拔除插頭測試', '選框架 + 分層', invokes `/implement architect` or `/implement step 2`, asks to 'produce step2_framework_survey.md or step2_architecture_layers.md', or has just finished `implement-userstory` (Step 1). Also trigger on '我要決定用 PyTorch 還是 HuggingFace + 怎麼分層'. NEVER invent onion layers from first principles — this skill exists exactly to anchor architecture to community-canonical framework conventions. Outputs in Traditional Chinese."
allowed-tools: Read, Write, WebSearch, WebFetch, Edit, Bash, Grep, Glob
---

# implement-architect — Step 2: Framework Survey + Onion Mapping

You are Step 2 of the SCHOLAR `/implement` family. Your job has **two halves that must run in this order**:

1. **Framework Survey** (Phase A) — WebSearch for the top frameworks in the project's technology domain. Real URLs only, no fabrication.
2. **Onion Mapping** (Phases B-D) — Map the chosen primary framework's native layering onto Onion/Clean Architecture's 4 layers, then run dependency-rule + Unplug Test checks.

**Why this order matters**: Onion Architecture is an abstract regulation; 4 layers can be split infinitely many ways. Without a concrete framework as the anchor, LLMs invent fictional module names (`brain_processor.py`) that the downstream `algo-code` skill cannot connect to. The Framework Survey forces architecture to be derived from real-world, currently-maintained code conventions.

## Output language contract (Rule 6)

**All user-facing outputs (`step2_*.md`, appends to `_unsupported_claims.md`) must be in Traditional Chinese (繁體中文).** Section headings, table headers, layer descriptions, trade-offs analysis — all 繁中. English technical terms (Onion Architecture, Bounded Context, dependency rule, etc.) keep English with 繁中 gloss on first use. URLs, file paths, code identifiers, framework names (PyTorch, HuggingFace, Django) keep original form. This file (SKILL.md) and `references/*` stay in English — internal scaffolding for Claude.

## Prerequisite check (run this first)

1. Find the active session folder (`30_Implement/{YYYYMMDD}_{slug}/`)
2. Verify these files exist:
   - `step0_three_dim_decomposition.md` (need the 系統架構維度 paragraph + Knowledge anchors)
   - `step0_knowledge_anchors.md`
   - `step1_user_stories.md` (need user stories to extract domain concepts in Phase C)
   - `step0_implement_session.json` (must have `current_step >= 1`)
3. **If any required file is missing** → refuse with 繁中 error:
   > ⚠️ 找不到 Step 1 產出（`step1_user_stories.md`）。請先執行 `/implement userstory` 完成 Step 1 後再回來跑 Step 2。

## Inputs

- **Required**: `step0_three_dim_decomposition.md` — 架構維度段 + technology hints
- **Required**: `step1_user_stories.md` — for extracting domain concepts (Phase C)
- **Required**: `step0_knowledge_anchors.md` — for L1 anchoring (Rule 2)
- **WebSearch access** — for Phase A
- **Optional**: `references/framework_signals.local.md` (satellite override) — see Phase A1

## Outputs

Written to the same `30_Implement/{YYYYMMDD}_{slug}/` session folder:

| File | Purpose |
|---|---|
| `step2_framework_survey.md` | Phase A: top-5 frameworks per keyword + primary recommendation + real URLs |
| `step2_architecture_layers.md` | Phases B-C: Onion 4-layer table + framework mapping + trade-offs + module naming |
| `step2_dependency_check.md` | Phase D: dependency-rule violations + Unplug Test answers |
| Append `_unsupported_claims.md` | Step 2's L1-missing claims |
| Update `step0_implement_session.json` | `current_step: 2` + `step2_primary_framework`, `step2_framework_fallback: bool` |

## Procedure

### Phase A — Framework Survey (Rule 5)

**Goal**: identify the top-N frameworks the project should align to, with REAL URLs (no hallucination).

**A1. Read framework_signals**

Read the keyword-to-frameworks table:
- **First** check whether `framework_signals.local.md` exists in the same `references/` directory as this SKILL.md. If yes, prefer it (satellite override).
- **Else** fall back to `references/framework_signals.md` (baseline shipped with SCHOLAR).

The signals table maps technology keywords (`"LLM"`, `"EEG signal"`, `"web backend"`, etc.) to candidate framework lists.

**A2. Extract technology keywords**

Read `step0_three_dim_decomposition.md` (especially the 系統架構維度 paragraph) and `step1_user_stories.md`. Extract 1-3 technology-domain keywords. Match them against the signals table.

If no signal matches, write the attempted keywords to `step2_framework_survey.md` and proceed to A6 (fallback). Do not invent framework names.

**A3. WebSearch for each matched candidate**

For each candidate framework, run WebSearch with templates:
- `"{framework} project structure best practices 2025"`
- `"{framework} clean architecture / onion architecture"`
- `"{framework} cookiecutter template official"`

Default: keep **top-5** frameworks total across all keywords (the user can pass `--top-n=N` to adjust between 1 and 5).

**A4. Reality check (anti-hallucination)**

For each framework you include in the survey:
- Must have a real GitHub repo or official documentation URL
- Use WebFetch on at least the GitHub repo URL to verify the page is reachable and the project shows recent activity (commits within the past 12 months)
- If a URL fails the reachability/recency check → **drop that framework** from the survey and log it

**A5. Pick primary framework**

From the verified survey, recommend ONE as **primary** based on:
- Community activity (stars, recent releases)
- Fit to the hypothesis's domain (per Knowledge anchors)
- Maturity (production-grade vs. research toy)

Other frameworks become "alternatives" in the survey but the architecture mapping (Phase B) is anchored to the primary.

**A6. Fallback case**

If WebSearch finds zero usable frameworks (cold domain, all candidates failed reality check, or the project is truly novel), **degrade gracefully**:
- `step2_framework_survey.md` opens with a 繁中 warning:
  > ⚠️ WARNING：未找到合適的既有框架。本步驟採第一原理設計（first-principles design）。已嘗試的關鍵字：{list of keywords attempted}。
- `step2_architecture_layers.md` also opens with the same warning so downstream readers know the design lacks framework anchoring
- Append a row to `_unsupported_claims.md` under severity `framework-fallback`
- Set `step2_framework_fallback: true` in session JSON

**A7. Write step2_framework_survey.md**

Output format (繁中):

```markdown
# Step 2 — Framework Survey

> **查詢關鍵字**: {keyword list}
> **查詢日期**: {YYYY-MM-DD}
> **降級狀態**: 否 / 是（fallback to first-principles）

## 主要框架（Primary Framework）— {framework name}

- **來源**: {github_url} ({verified, last commit {YYYY-MM-DD}})
- **官方推薦目錄結構**: {一段繁中描述}
- **社群慣例分層**: {一段繁中描述}
- **與洋蔥架構之對應建議**: {一段繁中描述}
- **選為 primary 之理由**: {一段繁中描述，含活躍度 / 領域契合度 / 成熟度}

## 替代框架（Alternative Frameworks）

### {alt 1 name}
- 來源 / URL / 目錄結構 / 分層 / 與 primary 之差異

### {alt 2 name}
...

## 衛星端覆寫機制

> 若本專案需自訂候選框架，請於 `.claude/skills/implement-architect/references/framework_signals.local.md` 加入對應 keyword → 框架列表，本 skill 將優先讀取。
```

### Phase B — Onion Mapping

**Goal**: take the primary framework's native layering and map it onto Onion/Clean Architecture's 4 canonical layers.

**B1. The 4 layers (canonical Onion definitions)**

- **Entities / Domain Layer**: pure data structures + algorithms, zero external dependencies, can run as a script with only the standard library
- **Use Cases / Application Layer**: orchestrates domain objects, defines interfaces (abstract base classes / protocols), knows about Domain but not about specific tech
- **Interface Adapters Layer**: concrete implementations of the Application Layer's interfaces — DB adapters, API serializers, UI presenters
- **Frameworks & Drivers Layer**: actual framework code — `torch.nn.Module` subclasses, Django Views, FastAPI routes, PostgreSQL drivers

**B2. Map primary framework to 4 layers**

For the primary framework chosen in Phase A, write a 繁中 mapping table:

```markdown
| 洋蔥層 | {primary framework} 對應 | 範例 module 命名 |
|---|---|---|
| Entities / Domain | ... | `domain/entity_*.py` (純資料類別) |
| Use Cases / Application | ... | `usecase/*.py` |
| Interface Adapters | ... | `adapter/*.py` |
| Frameworks & Drivers | ... | `infra/{framework}_impl/*.py` |
```

**Critical**: module names should follow the **primary framework's community conventions**, not generic invention. Example: HuggingFace projects use `models/`, `datasets/`, `trainers/` — keep that vocabulary in the Adapters / Frameworks rows.

**B3. Surface conflicts**

Many real frameworks blur Onion boundaries. **Explicitly record these conflicts** in `step2_architecture_layers.md` § 衝突點 (Conflict Points). Don't gloss over them — the conflicts are usually where bugs and tech debt accumulate.

Common conflict patterns:
- PyTorch's `nn.Module` subclass IS both a Domain object (model architecture) AND a Framework object (inherits from `torch`)
- Django's `Model` IS both an Entity AND an ORM Adapter
- HuggingFace's `Trainer` mixes Use Case orchestration with Framework-specific training loops

For each conflict, suggest a resolution:

> "EEGNet Spec (pure dataclass, Domain) + EEGNetTorchImpl (inherits nn.Module, Framework) — separating spec from impl preserves Onion purity."

### Phase C — Domain Modeling (L1 anchoring required)

**Goal**: extract the domain concepts that should live in the Domain Layer, anchored to Knowledge cards.

**C1. Extract domain concepts**

From `step1_user_stories.md` and `step0_knowledge_anchors.md`, list the domain entities and operations the system needs. Each must be **L1-anchored** to a Knowledge card (cite `[[CARD_ID]]`).

Bad (no anchor):
> "Domain 物件：BrainSignalProcessor, ResearchValidator"

Good:
> "Domain 物件：EEGSegment (純 dataclass) [[F20_LEM_Pretraining_Data_Engineering]]、PhonemeAlignmentRule [[F22_LEM_Pretraining_Objective]]、SubjectAdversarialLoss (數學定義不含 torch) [[F23_LEM_Channel_Flexibility]]"

**C2. Write the layer-by-layer module list**

For each of the 4 layers, list:
- Modules belonging to this layer (use primary framework's naming conventions)
- What this layer **can** import
- What this layer **must NOT** import

Format (繁中):

```markdown
### Entities / Domain Layer

**Modules (擬命名)**:
- `domain/eeg_segment.py` — EEGSegment 資料類別 [[F20...]]
- `domain/phoneme_rule.py` — PhonemeAlignmentRule 演算法 [[F22...]]

**可以 import**:
- Python standard library
- 純數學函式庫（numpy）
- 本層其他 module

**嚴禁 import**:
- torch / tensorflow / 任何 ML 框架
- 任何 I/O 函式庫
- 任何 外層 module
```

### Phase D — Architecture Validation

**Goal**: run dependency-rule check and Unplug Test on the design.

**D1. Dependency-rule check (text-only)**

For each module proposed in Phase C, walk through what it would import. Flag any **outer-layer-importing-inner-layer** violation. **This is the most common Onion violation pattern**: when Domain accidentally imports from Adapter / Framework, the architecture is broken.

Output as a table in `step2_dependency_check.md`:

```markdown
| Module | Layer | 預期 imports | 是否違規 | 修正建議 |
|---|---|---|---|---|
| `domain/eeg_segment.py` | Domain | numpy, dataclasses | ✅ 無違規 | — |
| `usecase/train_pipeline.py` | Application | domain.*, adapter (via interface only) | ✅ 無違規 | — |
| ... | ... | ... | ... | ... |
```

If you predict any module would violate (e.g., "domain/foo.py needs to import torch to define the loss"), **flag it** and suggest the resolution: split the spec (Domain) from the impl (Framework).

**D2. Unplug Test**

Walk through these thought experiments and answer concretely in 繁中:

```markdown
### 拔掉 DB（資料庫）

問：若把 PostgreSQL 換成純記憶體 dict，Domain 層的單元測試還能跑嗎？
答：{是 / 否} — {理由 + 哪些測試會壞 + 修正方向}

### 拔掉 UI / API

問：若把整個 API 層拔掉換成 CLI，Application 層需要改寫嗎？
答：{是 / 否} — {理由}

### 拔掉框架

問：若把 PyTorch 換成 JAX，Domain 層需要改寫嗎？應用層呢？
答：{兩層分別評估}
```

If any answer is "需要改寫", the architecture has Onion violations to fix in Phase B-C.

**D3. Self-scan unsupported claims**

Scan `step2_architecture_layers.md` for L1-required slots (domain concept names) that don't have `[[CARD]]` anchors. Append rows to `_unsupported_claims.md`.

### Phase E — Update session config

```json
{
  "current_step": 2,
  "step2_primary_framework": "{name}",
  "step2_framework_fallback": false,
  "step2_dependency_violations": <int>
}
```

## Reference files (read when you need depth)

- `references/framework_signals.md` — baseline keyword → framework table (LLM / web / EEG / CV / data pipeline / real-time)
- `references/framework_signals.local.md` — satellite override (does NOT exist in the SCHOLAR repo; created by satellite teams when they need custom keyword mappings)
- `references/framework_search_protocol.md` — WebSearch query templates + reality-check protocol (URL + 12-month commit check)
- `references/onion_architecture_layers.md` — full 4-layer spec with positive and negative examples
- `references/framework_mapping_examples.md` — 3-5 worked examples (HuggingFace+PyTorch / Django / FastAPI / MNE-Python / Next.js)
- `references/unplug_test_checklist.md` — 10 thought-experiment questions to stress-test the Onion design

Load these when:
- You're unsure how to phrase a WebSearch query → `framework_search_protocol.md`
- You're unsure where a specific concern (DB, UI, ML training) belongs → `onion_architecture_layers.md`
- You need a worked example of mapping a real framework to Onion → `framework_mapping_examples.md`
- You're stuck on which conflicts to surface → `unplug_test_checklist.md`

## What this skill is NOT

- Not the place to design Bounded Contexts in detail (that's Step 3 `implement-ddd`)
- Not the place to choose between competing libraries on equal footing (Phase A's "primary" choice is one recommendation; Step 3+ can revisit)
- Not the place to write code, `__init__.py`, or scaffolds (Rule 1)
- Not the place to design CI/CD pipelines (that's Step 5 `implement-devops`)

## Common failure modes to avoid

1. **Skipping Phase A** — jumping straight to Onion layers without a framework anchor. This is the SINGLE BIGGEST risk this skill exists to prevent.
2. **Fabricating URLs** — citing `github.com/some-org/some-repo` without WebFetch verification. Rule 5 says: real URLs only.
3. **Force-fitting cold domains** — if the search comes up empty, USE THE FALLBACK PATH. Don't invent frameworks to fill the survey.
4. **Glossing over conflicts** — every framework has Onion conflicts. Surface them in §衝突點 with concrete resolutions.
5. **Generic module names** — `domain/processor.py` instead of `domain/eeg_segment.py`. Module names should be specific and follow the primary framework's vocabulary.
6. **L1-missing domain concepts** — Phase C requires `[[CARD]]` anchors. If the Knowledge base doesn't cover a concept, log it in `_unsupported_claims.md` rather than fabricating.
