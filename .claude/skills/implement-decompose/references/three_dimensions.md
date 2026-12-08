# Three Dimensions of Requirement Analysis — Operational Rewrite

This file expands `01_core_ideas/implement.md` §「三個維度」into LLM-operable form. Load this when you're unsure how to split a requirement along the three axes.

## Why three dimensions?

Software requirements are inherently 3D. Compressing them onto one axis (e.g., "just write user stories") loses information. The three axes are mutually orthogonal but each is necessary:

| Axis | Question it answers | What happens if missing |
|------|--------------------|-----------------------|
| Functional (Y) | What does the system do, for whom, and why? | Engineers build the wrong thing efficiently |
| Architecture (X) | How is the system shaped? Where does logic live? | Code rots within months; tests get slow; refactoring becomes impossible |
| Process (Z) | How does the system get built, tested, deployed, maintained? | Project never ships; quality is unreproducible |

Step 0 sketches all three. Steps 1–6 refine them one at a time.

## Dimension 1 — Functional Requirements (Y axis)

What to write in the Functional paragraph at Step 0:

- **Target user** — A specific role, not "users". E.g., "臨床 EEG 研究者", "BCI 系統開發者". **Anchor to a Knowledge card** if at all possible.
- **Problem statement** — What is broken or missing today? Quote the hypothesis if relevant.
- **Value delivered** — What measurable outcome does the user get?

Stay at intent level. Don't specify UI, don't specify storage. Those are architecture concerns (Dimension 2) and don't belong here.

Bad example:
> "系統需要串接 HuggingFace API 並產生 embedding."

Good example:
> "本系統服務 [[B04_LEM_system]] 中所述之 EEG-to-language 研究者，他們需要快速比較自家預訓練模型與 LaBraM/CBraMod 之 cross-subject decoding 效果，目前缺乏統一基準與一鍵評估流程，導致每篇論文重複造輪子。本系統提供標準評估管線，使比較成本從週級降至小時級。"

## Dimension 2 — System Architecture (X axis)

At Step 0, architecture is **rough**. You're sketching the split between:

- **Core domain logic** — Pure computation, free of frameworks. For LEM-style projects: signal processing math, model architecture definitions (as math, not as `torch.nn.Module`), evaluation metrics formulas.
- **Application orchestration** — How the use cases compose domain operations. E.g., "preprocess → tokenize → forward → score".
- **Infrastructure / framework concerns** — Specific tech stack: PyTorch, HuggingFace Trainer, wandb, PostgreSQL, FastAPI. Mention them so they're acknowledged, but don't commit yet — Step 2 (`implement-architect`) does the formal Onion mapping after a Framework Survey.

What to anchor: every named domain concept (e.g., "phoneme-onset masking") should cite a Knowledge card. If a concept is genuinely new to the satellite, say so explicitly — the gap is information, not a problem.

Bad example:
> "用 Python 寫一個工具。"

Good example:
> "核心領域邏輯包含 phoneme-onset masking ([[F22_LEM_Pretraining_Objective]]) 與 subject-adversarial loss ([[F23_LEM_Channel_Flexibility]]) 兩個演算法；應用層協調預訓練資料 pipeline 與評估 pipeline；基礎設施層預期需要 PyTorch + HuggingFace ecosystem，但具體框架選型留給 Step 2 framework survey 決定。"

## Dimension 3 — Engineering Process (Z axis)

The five SDLC stages (from `implement.md`): 需求工程 → 系統設計 → 開發實作 → 系統測試 → 部署維運.

At Step 0, list:

- **Which stages does this requirement actually touch?** A pure-analysis project might skip deployment; a clinical tool definitely doesn't.
- **Unusual process risks** — data scarcity, ethics review, multi-site deployment, regulatory approval, very long training runs, etc. These shape Steps 4–6.

Don't write a full SDLC plan here. That's Step 4 (`implement-sdlc`). Just flag what's noteworthy.

Bad example:
> "會經過設計、開發、測試、部署。" (空泛無資訊)

Good example:
> "需求橫跨完整五階段 SDLC，但有兩個非典型風險：(a) 預訓練資料涉及多個機構之 IRB 授權 ([[F20_LEM_Pretraining_Data_Engineering]])，需求工程階段必須提早與法務介入；(b) 跨受試者評估 ([[L04_LEM_Eval_Pretraining_Feedback_Failure]]) 在傳統 CI 環境難以重現，系統測試階段需要設計 representative subset 的 smoke benchmark，否則 PR review cycle 會崩潰。"

## How the three feed into 2D Intuitive Seeds

After the three dimension paragraphs are written, the Seeds (0c) are **pairwise sketches** — quick intuition about what happens when two dimensions collide:

| Pair | Seed name | What it sketches |
|------|-----------|------------------|
| Functional × Architecture | DDD Seed | Possible Bounded Contexts (groups of user stories that share a domain) |
| Architecture × Process | DevOps Seed | Test strategy risk points; CI/CD topology hints |
| Functional × Process | Agile Seed | Sprint scale guess; main story dependencies |

Each Seed is 50–100 chars, intentionally underspecified. The real designs come in Steps 3 / 5 / 6, which will read these Seeds as starting anchors and log any corrections.
