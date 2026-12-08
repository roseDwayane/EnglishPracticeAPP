# INVEST Rubric (0-5 scale)

Load this file when you're scoring a User Story on INVEST. Each of the six dimensions gets a 0-5 integer score.

Thresholds:
- **0-2** = significant problem. If **S ≤ 2 OR E ≤ 2**, the story auto-escalates to a Use Case (per SKILL.md §1e).
- **3** = acceptable
- **4-5** = strong

Scoring is judgment-based, not mechanical. Always write a one-sentence rationale referencing concrete evidence (anchored to `[[CARDS]]` where possible — L2 lineage is fine).

---

## I — Independent

"Can this story be developed and delivered without strict ordering dependencies on other stories?"

| Score | Meaning |
|---|---|
| 0 | Story has a hard prerequisite that must ship first, AND its own value requires the prerequisite to be in production. |
| 2 | Story technically depends on another story's interface, but mocks are feasible during dev. |
| 3 | Story has 1-2 soft dependencies (shared types, shared infra) that don't block development. |
| 4 | Story is mostly standalone; integration is the only coupling. |
| 5 | Story is genuinely standalone; can ship, demo, and validate in isolation. |

**Common pitfalls**: rating I=5 when the story actually depends on a foundational story (auth, data ingestion). Walk through "can a fresh team start this without anything else built yet?"

## N — Negotiable

"Does the story describe *what* the user needs rather than mandate *how* to build it?"

| Score | Meaning |
|---|---|
| 0 | Story prescribes specific UI elements, libraries, or implementation algorithms. |
| 2 | Story implies a specific approach but leaves room for one alternative. |
| 3 | Story focuses on user goal; engineers can choose between ≥2 plausible implementations. |
| 4 | Story is implementation-agnostic; multiple tech-stack choices remain open. |
| 5 | Story is purely intent-level; any reasonable engineering team would propose a similar set of solutions. |

**Common pitfalls**: stories written as "use PostgreSQL to store..." rate N=0. Stories written as "persist subscription state durably" rate N=4+.

## V — Valuable

"Is the delivered value real, specific, and important to the user (not the engineering team)?"

| Score | Meaning |
|---|---|
| 0 | No clear user value, or value is engineer-flavored ("clean up tech debt"). |
| 2 | Value exists but isn't quantified or anchored to a Knowledge card. |
| 3 | Value is named and anchored; magnitude is unclear. |
| 4 | Value is named, anchored, and has a rough magnitude ("降至小時級"). |
| 5 | Value is named, anchored, and has a measurable target ("降至 < 5 分鐘"). |

**Common pitfalls**: "提升效率" → V=0. "Reduce mean response time from 18h to <5min, per [[B_billing_domain]]" → V=5.

## E — Estimable

"Can a developer rough-estimate this story's effort within a 2x error bound?"

| Score | Meaning |
|---|---|
| 0 | No idea — unknown unknowns dominate (novel algorithm, no reference implementation, no domain knowledge). |
| 2 | Maybe estimable, but high variance — depends on integration with unknown external system. |
| 3 | Estimable to within a sprint (rough order: small/medium/large). |
| 4 | Estimable to within 2-3 days; similar stories shipped before. |
| 5 | Estimable to within hours; routine work with strong reference. |

**Common pitfalls**: research-heavy stories often rate E=1-2, which **triggers escalation to Use Case**. That's correct behavior — formalize the unknowns rather than hide them.

## S — Small

"Can one or two developers complete this story within one sprint (≤ 2 weeks)?"

| Score | Meaning |
|---|---|
| 0 | Multi-month effort; really a feature or epic, not a story. |
| 2 | Multi-sprint; needs to be split before development. |
| 3 | Tight 2-week sprint; one developer can finish. |
| 4 | Half-sprint; comfortable buffer. |
| 5 | <3 days; trivially shippable. |

**Common pitfalls**: stories that include data collection, model training, and evaluation in one story rate S=1. Those should be 3-4 stories. **S ≤ 2 triggers Use Case escalation.**

## T — Testable

"Is there an unambiguous way to determine 'done'?"

| Score | Meaning |
|---|---|
| 0 | "Done" is subjective; no Gherkin scenario can capture it. |
| 2 | Testable in principle, but requires production-scale data or full system to validate. |
| 3 | Testable via integration test; Gherkin scenarios cover happy path + 1 failure. |
| 4 | Testable via unit + integration; Gherkin covers happy path + edge cases. |
| 5 | Fully testable via automated suite; no manual validation step needed. |

**Common pitfalls**: stories about "user satisfaction" or "design quality" rate T=0-1. Those aren't engineering stories; they're product/design tasks.

---

## How to use the rubric in practice

1. For each story, draft initial scores in your head.
2. Write a one-sentence rationale per dimension. **The rationale is what catches bad scores** — if you can't articulate why, the score is probably wrong.
3. Check the threshold: any S ≤ 2 or E ≤ 2 triggers Use Case escalation. Don't argue with the threshold; that's the contract.
4. Total score = informational, not actionable. **The individual S and E scores are what gate the workflow.**

## Worked example

Story: "身為 [[B04_LEM_system]] 之 EEG-to-language 研究者，我想要從 6 個語料聯集中產生統一格式的 pretraining tensor，以便於將語料準備時間從週級降至天級 [[F20_LEM_Pretraining_Data_Engineering]]."

| 維度 | 分數 | 理由 |
|------|------|------|
| I | 4 | 僅依賴 raw 語料下載，與下游模型訓練解耦 (derived from [[F20]]) |
| N | 4 | 描述意圖；資料格式選 HDF5 / WebDataset / Arrow 皆可 |
| V | 5 | 量化價值已錨定（週→天） + 引用 [[F20]] |
| E | 3 | 6 個語料中 4 個有歷史經驗，2 個首次處理；中度變異 |
| S | 2 | **超過 2 週**：強制對齊 + IRB 確認可能各需 1 sprint → **觸發 Use Case 升級** |
| T | 4 | Gherkin 可寫：給定 6 個 raw dataset → 產出 1 個 tensor → 形狀 + dtype + label 對齊 |

S=2 → escalate to UC-1 in `step1_use_cases.md`.
