# Gherkin (Given-When-Then) Cheatsheet

Load this file when you're writing acceptance criteria for a User Story and need to nail the level of abstraction.

## The structure

```
**Scenario**: <one-sentence scenario name>
- **Given** <precondition / initial state>
- **When** <triggering action>
- **Then** <expected outcome, with a measurable assertion>
```

You can chain `And` after any of the three clauses for compound preconditions / actions / assertions.

## Rules of thumb

### Rule 1: Then must be measurable

The most common failure is vague Then clauses. "系統正常運作" is not a Then; it's a hope.

Acceptable Then clauses include:
- A specific numeric assertion: "BLEU-1 ≥ 0.42"
- A specific state name: "subscription 狀態變為 `past_due`"
- A specific output format: "回傳 JSON 含 `invoice_id` 欄位"
- A specific UI element: "出現 `匯出成功` toast 訊息"
- A specific log / event: "audit log 記錄一筆 type=`plan_change` 事件"

Unacceptable:
- "成功" / "正確" / "正常" (alone, without binding to a state or value)
- "效能良好" (no number)
- "使用者滿意" (untestable from system side)

### Rule 2: Given describes state, not history

Bad: "Given 使用者已經登入並完成過 5 次匯出"

This embeds a process. Better: capture the *state* that 5 successful exports leave behind:

Good: "Given 使用者 session active，且其 `export_count = 5`"

If the history really matters (e.g., rate-limiting depends on past hour's count), encode the relevant state directly.

### Rule 3: When is one action, not a sequence

Bad: "When 使用者點開選單、選擇匯出、確認檔名、按下儲存"

That's 4 actions. Each should have its own scenario (or this should be split).

Good: "When 使用者觸發匯出當期帳單 PDF 之指令"

### Rule 4: Don't bind to UI implementation

Bad: "When 使用者點擊 `#export-btn` 按鈕"

The button name will change; the test will rot.

Good: "When 使用者觸發 `匯出帳單` 操作"

The skill describes intent; the engineer maps intent to UI elements in the test layer.

### Rule 5: One scenario = one happy path or one explicit failure

If you find yourself writing `And When ... And Then ... And When ... And Then ...`, you have two scenarios glued together. Split them.

## How many scenarios per story?

| Story complexity | Target scenario count |
|---|---|
| Simple, one happy path | 1 scenario |
| Has notable edge case | 1-2 scenarios |
| State machine transitions | 2-4 scenarios (one per legal transition) |

If you need >4 scenarios for one story, the story might really be 2 stories. Reconsider before piling on more Given-When-Thens.

## Worked example (繁中)

User Story:
> 身為 [[B_billing_domain]] 之 SaaS 客戶 admin，
> 我想要匯出本期帳單為 PDF，
> 以便於提交至公司報帳系統並維持月結準時率（>95%）。

Scenarios:

```markdown
**Scenario 1**: 本期帳單尚未結算就匯出
- Given admin 已登入，且當期 invoice 狀態為 `draft`
- When admin 觸發 `匯出當期帳單 PDF` 操作
- Then 系統回傳 `400 Bad Request` 含錯誤碼 `INVOICE_NOT_FINALIZED`
- And 不產生 PDF 檔案

**Scenario 2**: 本期帳單已結算之正常匯出
- Given admin 已登入，且當期 invoice 狀態為 `finalized`
- When admin 觸發 `匯出當期帳單 PDF` 操作
- Then 系統於 ≤ 3 秒內回傳含 PDF 連結之 200 回應
- And PDF 含 invoice_id、客戶名稱、明細、稅額、總額五項必要欄位
- And audit log 記錄一筆 type=`invoice_export` 事件
```

Notice: every Then has a measurable assertion. Status codes, time bounds, required fields, log events.

## When to skip Gherkin

For pure CRUD operations (create user, read invoice, update email, delete attachment), Gherkin tends to over-specify. Write one minimal scenario or skip outright and rely on the API contract layer.

Reserve Gherkin for:
- State transitions (subscription lifecycle, order status)
- Business rules (proration, eligibility checks)
- Cross-system coordination (webhook handling, async jobs)
