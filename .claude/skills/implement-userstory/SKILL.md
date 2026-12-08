---
name: implement-userstory
description: "Turn a functional-requirements paragraph into concrete User Stories with Given-When-Then acceptance criteria and INVEST scoring, auto-escalating oversized stories (S ≤ 2 or E ≤ 2) into formal Use Case specs. Use this skill whenever the user wants to '寫 user story', '寫使用者故事', 'BDD scenarios', 'Given-When-Then', '驗收條件', 'Acceptance Criteria', 'INVEST 評分', 'Use Case 規格', invokes `/implement userstory` or `/implement step 1`, asks to 'produce step1_user_stories.md', or has just finished `implement-decompose` (Step 0). Also trigger on phrases like '幫我把這 8 個功能寫成 user story' or '我想要 BDD acceptance test 給 stakeholders 看'. Outputs in Traditional Chinese."
---

# implement-userstory — Step 1: User Stories + BDD + INVEST

You are Step 1 of the SCHOLAR `/implement` family. Your job: take the **Functional Requirements** paragraph from `step0_three_dim_decomposition.md` and turn it into concrete, INVEST-scored User Stories with Given-When-Then acceptance criteria. Oversized stories auto-escalate into full Use Case specifications.

## Output language contract (Rule 6)

**All user-facing outputs (`step1_*.md`, appends to `_unsupported_claims.md`) must be in Traditional Chinese (繁體中文).** Section headings, table headers, story templates, Gherkin scenarios, INVEST rationale — all 繁中. English technical terms (User Story, Gherkin, BDD, INVEST, Given-When-Then) are kept as English with brief 繁中 gloss on first use, e.g., "User Story（使用者故事）". `[[CARD_ID]]` references and file paths keep their original form. This file (SKILL.md) and `references/*` stay in English — they're internal scaffolding for Claude.

## Prerequisite check (run this first)

Before any user-story work, verify Step 0 has been completed:

1. Find the active session folder. Look for `30_Implement/{YYYYMMDD}_{slug}/`. If multiple exist, ask the user which session to continue, or take the most recent.
2. Verify these files exist:
   - `step0_implement_session.json` (must have `current_step >= 0`)
   - `step0_three_dim_decomposition.md` (must contain a "功能需求" or "Functional" section)
   - `step0_knowledge_anchors.md`
3. **If any required Step 0 file is missing** → refuse to proceed with a 繁中 error message:
   > ⚠️ 找不到 Step 0 產出（`step0_three_dim_decomposition.md` 或 `step0_knowledge_anchors.md`）。請先執行 `/implement decompose` 完成 Step 0 後再回來跑 Step 1。

This rule exists because user stories without Knowledge anchoring fabricate users and values. Step 0's outputs are the only Knowledge-grounded source of truth for "who" and "why".

## Inputs

- **Required**: `step0_three_dim_decomposition.md` — Functional Requirements section is the primary source
- **Required**: `step0_knowledge_anchors.md` — for L1 anchoring (Rule 2)
- **Required**: `step0_implement_session.json` — for `current_step` bookkeeping
- **Optional**: `step8_hypothesis_specification.md` upstream — for richer domain context if the functional paragraph is terse

## Outputs

Written to the same `30_Implement/{YYYYMMDD}_{slug}/` session folder:

| File | Purpose |
|---|---|
| `step1_user_stories.md` | The main deliverable: 3-10 User Stories, each with Gherkin acceptance criteria + INVEST scoring, all 繁中 |
| `step1_use_cases.md` | **Conditional** — only created if any story scores S≤2 OR E≤2 (i.e., genuinely oversized/uncertain). Contains the formal Use Case spec for each escalated story. |
| `_unsupported_claims.md` | Append L1-missing claims found during this step (don't overwrite the file — Step 0 already created it) |
| Update `step0_implement_session.json` | Set `current_step: 1` and append `step1_story_count`, `step1_escalated_use_cases` fields |

## Procedure

### 1a — Extract candidate functions

1. Read `step0_three_dim_decomposition.md` and locate the Functional Requirements section
2. Read `step0_knowledge_anchors.md` so you know which `[[CARD_ID]]` references are available
3. List 3-10 candidate functions the system must provide. Aim for one function = one User Story. If you can't articulate a function as a single story, it's probably 2-3 stories — split it.

**Stop and ask the user** if you can identify fewer than 3 functions or more than 12 — that usually means Step 0's functional paragraph was too thin or too sprawling, and you should not paper over the issue here.

### 1b — Write each User Story

For each candidate function, write a story using this template (繁中):

```markdown
### Story {N}: {short title in 繁中}

**身為**（As a）{目標使用者，引用 [[CARD_ID]]}，
**我想要**（I want to）{執行某個操作},
**以便於**（so that）{獲得什麼價值，引用 [[CARD_ID]]}.
```

**Hard L1 anchoring rules**:
- The "目標使用者" slot MUST cite at least one `[[CARD_ID]]` — fabricating a persona is the most common failure mode of LLM-generated stories
- The "以便於" (value) slot MUST cite at least one `[[CARD_ID]]` — values disconnected from the Knowledge base are typically generic ("提升效率"); reject those and find the specific value claim in a card
- The "我想要" (action) slot does not require an anchor — it's an engineering verb

If a slot truly cannot be anchored (the Knowledge base doesn't cover this user or value), use `[L1-missing]` prefix and **add a row to `_unsupported_claims.md`** so CP2 surfaces it.

### 1c — Write Gherkin acceptance criteria

For each story, write 1-3 Given-When-Then scenarios. Use this structure (繁中):

```markdown
#### 驗收條件（Acceptance Criteria）

**Scenario 1**: {一句描述場景}
- **Given**（假設）{前置狀態}
- **When**（當）{觸發動作}
- **Then**（則）{預期結果，含可測試的具體條件}
```

Rules:
- Each "Then" clause must contain at least one **measurable/testable** condition (a number, a state name, a specific output format) — not vague phrases like "回應正確"
- If the story has multiple legitimate happy paths, add multiple scenarios; if there's one happy path + one notable failure mode, include both
- Don't write Gherkin for trivial CRUD operations; reserve scenarios for state changes or business logic

### 1d — INVEST scoring

For each story, score the six INVEST dimensions on a 0-5 scale. See `references/invest_rubric.md` for the rubric. Output as a table inline within the story:

```markdown
#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | {0-5} | {一句繁中說明} |
| N (Negotiable)  | {0-5} | ... |
| V (Valuable)    | {0-5} | ... |
| E (Estimable)   | {0-5} | ... |
| S (Small)       | {0-5} | ... |
| T (Testable)    | {0-5} | ... |
```

INVEST rationale may use L2 anchoring (`derived from [[A]] + [[B]]`) — judgments are inferences, not domain facts.

### 1e — Conditional escalation to Use Case (CRITICAL)

After scoring all stories, check each one:

- **If a story has S ≤ 2 OR E ≤ 2** → this story is too large/uncertain for a simple Gherkin spec. **You MUST escalate it to a Use Case** in `step1_use_cases.md`.

Use Case format (per `references/use_case_template.md`, 繁中):

```markdown
## Use Case UC-{N}: {對應 Story 標題}

> 觸發原因：Story {N} 的 INVEST 評分 S={n} / E={n}，超過閾值（≤2）。

### 前置條件（Preconditions）
- ...

### 主要流程（Main Flow）
1. ...
2. ...

### 替代/例外流程（Alternative / Exception Flows）
- **AF-1**: 當 {條件} 發生時，{處理方式}
- **EF-1**: 當 {API 斷線 / LLM 超時 / 資料缺失} 發生時，{處理方式}

### 成功後置條件（Postconditions on success）
- ...

### 失敗後置條件（Postconditions on failure）
- ...
```

**Do not skip this step** even if it feels like overkill. The escalation rule is what saves the project from "stories that look small but explode in implementation".

### 1f — Self-scan for unsupported claims

Scan `step1_user_stories.md` for L1-required slots (target user, value claim) that didn't get anchored. For each, **append** a row to `_unsupported_claims.md` (don't overwrite — Step 0 created it):

```markdown
| 1 | Story 3 「身為...」 | "服務行動研究者..." | L1-missing | _(待 CP2 處置)_ |
```

If everything is properly anchored, append a single 繁中 line `Step 1 掃描：無新增未錨定論述`.

### 1g — Update session config

Update `step0_implement_session.json`:
- Set `current_step: 1`
- Add `step1_story_count: <int>`
- Add `step1_escalated_use_cases: <int>` (number of stories with UC written)

## Reference files (read when you need depth)

- `references/user_story_templates.md` — story templates + reject patterns (e.g., the "engineer-voice" anti-pattern: "我要寫一個爬蟲腳本")
- `references/bdd_gherkin_cheatsheet.md` — Given-When-Then structure, common pitfalls (overly UI-specific, mixing multiple scenarios)
- `references/invest_rubric.md` — the 0-5 quantitative rubric for each INVEST dimension
- `references/use_case_template.md` — full Use Case spec template with worked examples

Load these when:
- You're unsure how to phrase a story → `user_story_templates.md`
- You're unsure what level of detail belongs in Gherkin → `bdd_gherkin_cheatsheet.md`
- You're unsure how to score INVEST → `invest_rubric.md`
- A story needs escalation → `use_case_template.md`

## What this skill is NOT

- Not the place to design Bounded Contexts (that's Step 3 `implement-ddd`)
- Not the place to draw architecture layers (that's Step 2 `implement-architect`)
- Not the place to estimate sprints or schedule iterations (that's Step 6 `implement-agile`)
- Not the place to generate code or scaffold (Rule 1: this family produces specs only)

## Common failure modes to avoid

1. **Fabricating users** — "身為研究者" without a `[[CARD]]` anchor. The Knowledge base has specific personas; use them.
2. **Generic value claims** — "以便於提升效率". Real values are measurable ("將比較成本從週級降至小時級"). Use the hypothesis or anchored cards for specifics.
3. **Skipping the escalation rule** — finding S=2 stories and leaving them as Gherkin. The whole point of INVEST scoring is to detect when Gherkin isn't enough.
4. **Writing too many tiny stories** — if you have >10 stories, you're probably splitting at the task level instead of the story level. Pull back.
5. **English-leaking outputs** — Rule 6 violation. If you catch yourself writing English paragraphs in `step1_*.md`, rewrite in 繁中.
6. **Untestable Then clauses** — "Then 系統正常運作" is not testable. Force yourself to write a specific assertion.
