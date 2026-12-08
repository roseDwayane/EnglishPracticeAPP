# User Story Templates and Anti-Patterns

Load this file when you're unsure how to phrase a User Story, or when you spot an anti-pattern in your draft.

## The canonical template

```
身為 (As a) <目標使用者，附 [[CARD_ID]]>,
我想要 (I want to) <執行某個操作>,
以便於 (so that) <獲得什麼價值，附 [[CARD_ID]]>.
```

The three slots correspond to **who / what / why**. If you can't answer all three crisply, the story isn't ready yet.

## Why the format matters

The User Story format forces three orthogonal questions to be answered atomically:

| Slot | Question | Why it matters |
|---|---|---|
| 身為 | Whose problem is this? | A function with no specific user is over-engineered or under-justified |
| 我想要 | What action does the user perform? | If the verb is technical ("import", "configure"), the story is engineer-flavored, not user-flavored |
| 以便於 | What value is delivered? | If the value is generic ("提升效率"), the story isn't worth shipping |

## Anti-patterns and how to fix them

### Anti-pattern 1: Engineer voice

❌ **Bad**: "系統要能串接 HuggingFace API 並解析 PDF"

This is a *technical task*, not a story. There's no user, no value.

✅ **Fix**: Surface the actual user behind the task.

> 身為 [[B04_LEM_system]] 中之 EEG-to-language 研究者，
> 我想要從 HuggingFace 一鍵載入預訓練 checkpoint 並在自家資料上 fine-tune，
> 以便於將跨受試者解碼基準的複現成本從週級降至小時級 [[F25_LEM_Evaluation_Benchmarking]]。

### Anti-pattern 2: Generic value claim

❌ **Bad**: "...以便於提升效率"

"Efficiency" is meaningless without a baseline. Tools don't ship to "be efficient"; they ship to make X% improvement on metric Y.

✅ **Fix**: Quote a specific value claim from the Knowledge base or hypothesis.

> ...以便於將原本 18 小時的客服回應時間降至 5 分鐘內 [[B_billing_domain]]。

### Anti-pattern 3: Fabricated persona

❌ **Bad**: "身為使用者..."

Generic "使用者" is a fabrication tell. Every project has specific personas — find them.

✅ **Fix**: Pull the persona from a Knowledge card. If no card matches, that's a Knowledge gap; log it in `_unsupported_claims.md`.

### Anti-pattern 4: Story tries to do too much

❌ **Bad**: "身為研究者，我想要同時上傳資料、訓練模型、產生報告、與發佈到 GitHub..."

This isn't a story; it's four stories glued together. INVEST's S (Small) will catch this at score ≤2.

✅ **Fix**: Split into 4 stories. Each gets its own INVEST score and Gherkin scenarios.

### Anti-pattern 5: UI-specific framing

❌ **Bad**: "身為使用者，我想要點擊『匯出』按鈕..."

The button is implementation; the story should describe intent at one abstraction level higher.

✅ **Fix**: 

> 身為 [[B_billing_domain]] 之 SaaS 客戶 admin，
> 我想要在不聯絡客服的前提下匯出本期帳單為 PDF，
> 以便於提交至公司報帳系統並維持月結準時率（>95%）。

## Decision tree for borderline cases

```
Is the user's role specific enough to cite a Knowledge card?
├── Yes → Write the story; the [[CARD]] is your anchor.
└── No → Is this a real user gap or a Knowledge base gap?
    ├── Real user gap (the system doesn't actually serve this user) → drop the story
    └── Knowledge base gap (the user exists but no card covers them) → flag with [L1-missing], log to _unsupported_claims.md
```

## How many stories should you produce?

| Functional paragraph complexity | Target story count |
|---|---|
| Narrow, single domain | 3-5 stories |
| Moderate, cross-cutting | 5-8 stories |
| Broad, multi-stakeholder | 8-12 stories |

If you find yourself writing >12 stories, you're probably listing tasks instead of stories. Tasks belong in `step6_sprint_plan.md` (Step 6 `implement-agile`), not here.

If you find yourself writing <3, the Functional paragraph from Step 0 was probably too thin — pause and ask the user whether to widen scope or rerun Step 0.
