# Proposed Description v2 — All 8 Skills

> Baseline 結果：8 個 skill 都 should-trigger **0/10**, should-not-trigger 10/10。整體準確率 50%。
> Root cause：description 過度使用 NOT-for clauses + internal scaffolding 語言（"Step N of /implement family"）。
> Fix: 動詞開頭、user-voice trigger phrases、最多 1 個 NOT-for clause。

---

## 1. `implement` (meta) — current 0/10 → target 9/10+

### Current (太多 NOT-for + scaffolding)
> Meta-skill orchestrating the full /implement pipeline — a 7-step Requirement Analysis system... [略] NOT for single-step work (use the matching implement-* sub-skill directly), NOT for research/literature work (use /research), NOT for manuscript writing (use /journal).

### Proposed v2
> Orchestrate the SCHOLAR `/implement` pipeline — turn a research hypothesis into a Knowledge-anchored engineering spec across 7 steps (3D decomposition → user stories → architecture → DDD → SDLC → DevOps → sprint plan), pausing at 4 human checkpoints. Use this skill whenever the user invokes `/implement`, `/implement new`, `/implement continue`, `/implement status`, `/implement step N`, asks to "run the implement pipeline", "走 implement pipeline", "從 hypothesis 到 sprint plan", "requirement to sprint", "需求分析流程", or wants to manage a multi-step requirement-analysis session that spans more than one of the implement-* sub-skills. Also trigger after `/research` when the user wants to move into engineering. Use the matching `implement-*` sub-skill (decompose / userstory / architect / ddd / sdlc / devops / agile) only when the user explicitly names a single step in isolation.

---

## 2. `implement-decompose` — current 0/10 → target 9/10+

### Proposed v2
> Decompose a research hypothesis into three engineering dimensions (Functional × Architecture × Process) with Knowledge-base anchoring and three 2D Intuitive Seeds (DDD / DevOps / Agile). Use this skill whenever the user wants to "拆需求", "需求拆解", "三維分析", "decompose a requirement", "anchor a hypothesis to the Knowledge base", "turn /research hypothesis into engineering requirements", invokes `/implement decompose` or `/implement new`, asks to "produce step0_three_dim_decomposition.md", or has just finished `/research` and wants to start engineering. Also trigger on phrases like "open Step 0 of /implement" or "Knowledge-anchored requirement analysis". The skill enforces a Hard Gate (refuses if `20_Knowledge/` is missing) and writes outputs in Traditional Chinese.

---

## 3. `implement-userstory` — current 0/10 → target 9/10+

### Proposed v2
> Turn a functional-requirements paragraph into concrete User Stories with Given-When-Then acceptance criteria and INVEST scoring, auto-escalating oversized stories (S ≤ 2 or E ≤ 2) into formal Use Case specs. Use this skill whenever the user wants to "寫 user story", "寫使用者故事", "BDD scenarios", "Given-When-Then", "驗收條件", "Acceptance Criteria", "INVEST 評分", "Use Case 規格", invokes `/implement userstory` or `/implement step 1`, asks to "produce step1_user_stories.md", or has just finished `implement-decompose` (Step 0). Also trigger on phrases like "幫我把這 8 個功能寫成 user story" or "我想要 BDD acceptance test 給 stakeholders 看". Outputs in Traditional Chinese.

---

## 4. `implement-architect` — current 0/10 → target 9/10+

### Proposed v2
> Design the system architecture by FIRST surveying real frameworks via WebSearch (top-5 verified URLs), THEN mapping the chosen primary framework to Onion / Clean Architecture's 4 layers with dependency-rule check and Unplug Test. Use this skill whenever the user wants to "系統架構", "架構設計", "洋蔥架構", "Onion Architecture", "Clean Architecture", "framework survey", "框架對齊", "依賴法則", "拔除插頭測試", "選框架 + 分層", invokes `/implement architect` or `/implement step 2`, asks to "produce step2_framework_survey.md or step2_architecture_layers.md", or has just finished `implement-userstory` (Step 1). Also trigger on "我要決定用 PyTorch 還是 HuggingFace + 怎麼分層". NEVER invent onion layers from first principles — this skill exists exactly to anchor architecture to community-canonical framework conventions. Outputs in Traditional Chinese.

---

## 5. `implement-ddd` — current 0/10 → target 9/10+

### Proposed v2
> Do Domain-Driven Design POSTERIOR to architecture — read user stories + Onion layers and project them into Bounded Contexts, Aggregate Roots, and Ubiquitous Language. Auto-recommends an evolution level (L0 Sketch / L1 Standard / L2 Full) based on project size so small projects don't over-engineer. Use this skill whenever the user wants to "DDD", "領域驅動設計", "界限上下文", "Bounded Context", "Aggregate Root", "聚合根", "Ubiquitous Language", "通用語言", "context map", "上下文映射", "DDD 演化", "L0 L1 L2", "evolution triggers", invokes `/implement ddd` or `/implement step 3`, asks to "produce step3_ddd_model.md", or has just finished `implement-architect` (Step 2). Also trigger on phrases like "幫我拆 bounded context" or "什麼時候該升級到 L2 full DDD?". Outputs in Traditional Chinese.

---

## 6. `implement-sdlc` — current 0/10 → target 9/10+

### Proposed v2
> Build a lightweight SDLC matrix: 5 canonical stages (需求工程 / 系統設計 / 開發實作 / 系統測試 / 部署維運) × Deliverables × quantified Definition-of-Done thresholds. Use this skill whenever the user wants to "SDLC", "工程生命週期", "5 階段", "Deliverables", "交付物", "DoD", "Definition of Done", "完成定義", "驗收標準", "每階段該交付什麼", invokes `/implement sdlc` or `/implement step 4`, asks to "produce step4_sdlc_dod.md", or has just finished `implement-ddd` (Step 3). Also trigger on phrases like "幫我列每 SDLC 階段的 DoD 量化指標" or "規劃需求工程到部署維運 5 階段". Narrowly scoped — does NOT do detailed test pyramid (that's implement-devops) or sprint plan (that's implement-agile). Outputs in Traditional Chinese.

---

## 7. `implement-devops` — current 0/10 → target 9/10+

### Proposed v2
> Design Test Pyramid (per Onion layer: Domain pure unit / Application mocked / Adapter integration / Framework smoke) + CI/CD Pipeline Map + deployment strategy (trunk-based / GitFlow / blue-green / canary) + quantified Health Metrics (MTTR / SLA / DORA Four Keys). Use this skill whenever the user wants to "測試金字塔", "Test Pyramid", "CI/CD", "部署策略", "deployment strategy", "健康度指標", "health metrics", "MTTR", "SLA", "blue-green", "canary", "金絲雀", "藍綠部署", "DORA metrics", invokes `/implement devops` or `/implement step 5`, asks to "produce step5_devops_strategy.md", or has just finished `implement-sdlc` (Step 4). Also trigger on phrases like "幫我選 trunk-based 還是 canary" or "per-layer 測試策略 + CI/CD". Outputs in Traditional Chinese.

---

## 8. `implement-agile` — current 0/10 → target 9/10+

### Proposed v2
> Produce a Sprint Plan: sequence User Stories by INVEST scoring + critical-path dependency analysis, allocate to 2-4+ sprints (more for L1+), and define Iteration Cadence (Scrum ceremonies + per-sprint metrics). Use this skill whenever the user wants to "排 sprint", "sprint 排程", "Sprint Plan", "sprint planning", "Story Sequencing", "故事排序", "critical path", "關鍵路徑", "iteration cadence", "迭代節奏", "敏捷規劃", "Agile 規劃", "planning poker", "story points", invokes `/implement agile` or `/implement step 6`, asks to "produce step6_sprint_plan.md", or has just finished `implement-devops` (Step 5). Also trigger on phrases like "我有 8 個 story + 4 個 UCs 排幾 sprint" or "找 critical path". Outputs in Traditional Chinese.

---

## 修改原則總結

對比每個 v1 vs v2，主要 3 個改動：

| 改動 | v1 example | v2 example |
|---|---|---|
| **去 internal scaffolding** | "Step 3 of the /implement family — Domain-Driven Design done POSTERIOR..." | "Do Domain-Driven Design POSTERIOR to architecture — ..." |
| **去多重 NOT-for clauses** | "NOT for X, NOT for Y, NOT for Z, NOT for W" | (none, or 1 inline note) |
| **加 user-voice triggers** | (僅有 keyword list) | + "幫我拆 bounded context", "我有 8 個 story 排 sprint" 等具體口語 |

---

## 預期效果

如果照 v2 改，預期：
- should-trigger pass rate: 0% → 70-90%
- should-not-trigger pass rate: 100% → 80-95%（會少 0-2 個 false positive，但整體 accuracy 上升）
- Overall accuracy: 50% → 80-90%

實際數字需要 apply 後重跑 baseline 驗證。
