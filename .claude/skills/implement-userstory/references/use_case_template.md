# Use Case Template — for stories with S ≤ 2 or E ≤ 2

A User Story explains *what* and *why* in one sentence. When INVEST flags the story as oversized or too uncertain, you need the formal Use Case structure to capture preconditions, branching flows, and failure handling.

This is **not optional polish** — it's the contract that prevents oversized stories from exploding during implementation.

## When to write a Use Case

Per SKILL.md §1e:
- If **S ≤ 2** → story too large; needs main flow + alternative flows broken out
- If **E ≤ 2** → story too uncertain; needs explicit unknowns and failure paths

Use Cases live in `step1_use_cases.md`, one section per escalated story. Reference the originating story by ID (e.g., `Story 3 → UC-3`).

## Template (繁中)

```markdown
## Use Case UC-{N}: {對應 Story 標題}

> **觸發原因**：Story {N} 的 INVEST 評分 S={n} / E={n}，超過閾值（≤2）。
> **對應 User Story**：見 step1_user_stories.md §Story {N}.

### 範圍（Scope）
{一句話劃定範圍：IN 包含什麼、OUT 排除什麼。引用 [[CARD]]}

### 主要使用者（Primary Actor）
{引用 [[CARD_ID]]}

### 利害關係人 / 利益（Stakeholders & Interests）
- {Actor 1}: {他/她在意什麼}
- {Actor 2}: ...

### 前置條件（Preconditions）
- {系統 / 資料 / 授權狀態}
- ...

### 觸發條件（Trigger）
{什麼事件啟動此 Use Case}

### 主要流程（Main Success Flow）
1. {Actor 做了什麼}
2. {系統回應什麼}
3. {Actor 做了什麼}
4. ...
N. **後置狀態**：{結束時的系統狀態}

### 替代流程（Alternative Flows）
- **AF-1（{條件描述}）**：於步驟 {n} 時若 {條件} 發生，{改走的路徑}
- **AF-2 ...**

### 例外流程（Exception Flows）
- **EF-1 — {例外名稱，如：上游 API 斷線}**：
  - 偵測時機：{哪個步驟、什麼訊號}
  - 處理：{重試 / 降級 / 回滾 / 通知}
  - 對 Actor 的可見影響：{錯誤訊息 / 部分結果 / 完全失敗}
- **EF-2 — {LLM 超時}**：...
- **EF-3 — {資料缺失 / 損壞}**：...

### 成功後置條件（Postconditions on Success）
- {系統狀態}
- {持久化 artifact}
- {Audit log / event}

### 失敗後置條件（Postconditions on Failure）
- {部分結果保留？}
- {何時可重試？}
- {人工介入閾值？}

### 開放問題 / 已知未知（Open Questions / Known Unknowns）
- {因為 E ≤ 2 列出來的未知；每條附「需要哪份資訊才能解開」}
- ...

### 預估拆解（Estimated Decomposition into smaller Stories）
> 因為 S ≤ 2，列出此 Use Case 應拆成的子 Story（供 Step 6 `implement-agile` 排程使用）。
- Story {N}.1 — {子標題}（預估 S ≈ {3-4}）
- Story {N}.2 — ...
```

## Why every section matters

| Section | Without it... |
|---|---|
| Scope | Implementation creeps outward; "while we're at it" features balloon the effort. |
| Preconditions | Engineers build features assuming preconditions that don't hold; production breaks. |
| Main Flow | Without explicit steps, parallel work diverges. |
| Alternative Flows | Edge cases get discovered in production. |
| Exception Flows | Failure modes get hand-waved into "try/catch and log". |
| Postconditions | "Done" becomes subjective. |
| Open Questions | E ≤ 2 unknowns stay implicit; surprises in dev. |
| Estimated Decomposition | S ≤ 2 stories don't get split until sprint planning, by which point the schedule is already broken. |

## Common shortcuts that backfire

- **Skipping Exception Flows** because "it'll obviously fail loudly". Failures in distributed / async / LLM-driven systems almost never fail loudly. Spell them out.
- **Skipping Open Questions** because "we'll figure it out". The point of escalation is to surface the unknowns *before* they become blockers.
- **Skipping Estimated Decomposition** because "we'll plan that in agile". The story scored S ≤ 2 *now*; if you don't note the decomposition, Step 6 will face the same blob.

## Worked snippet

For the LEM corpus-unification story (S=2, E=3) from `invest_rubric.md`:

```markdown
## Use Case UC-1: 統一 6 個 EEG 語料為單一 pretraining tensor

> 觸發原因：Story 1 的 INVEST 評分 S=2 / E=3，S 超過閾值（≤2）。
> 對應 User Story：見 step1_user_stories.md §Story 1.

### 範圍
**IN**: 6 個語料 (Chisco / 3M-CPSEED / Thinking-Out-Loud / ChineseEEG / KARA-ONE / ArEEG)
之下載、resample 至 256 Hz、64-channel 對齊、phoneme-onset annotation、subject-level split。
**OUT**: 模型架構、訓練流程、評估指標。

### 前置條件
- 6 個語料之 IRB 授權與下載連結已備齊 [[F20_LEM_Pretraining_Data_Engineering]]
- ≥ 50 TB 儲存空間
- Whisper-Forced-Aligner pipeline 可用

### 主要流程
1. 下載 6 個語料 raw 檔（並行；rate-limited per source）
2. 計算各語料原生 sampling rate / channel layout；輸出 metadata.json
3. Resample 至 256 Hz；統一至 64 channel layout via spatial interpolation
4. ...（略）

### 例外流程
- **EF-1 — 某語料下載失敗或鏡像不可用**：以 backup mirror 重試 3 次；仍失敗則繼續其餘語料，
  並於最終 tensor metadata 標記 `partial_corpus = true`。
- **EF-2 — phoneme-onset 對齊 confidence < 0.7**：將該 segment 標記為 `low_align_conf`，
  進入 pretraining 時以低權重採樣（非完全丟棄，符合 [[L04_LEM_Eval_Pretraining_Feedback_Failure]]）。

### 預估拆解
- Story 1.1 — 6 語料下載 + 儲存佈建（S ≈ 4，可 1 sprint 完成）
- Story 1.2 — Resample + channel alignment 工具庫（S ≈ 3）
- Story 1.3 — Phoneme-onset annotation pipeline（S ≈ 2，可能再拆）
- Story 1.4 — Subject-level split 與 leakage 防護單元測試（S ≈ 4）
```

Notice: the IN/OUT scope, the explicit decision in EF-2 (low weight rather than drop), and the decomposition into 4 smaller stories with S ≈ 3-4. This is the kind of clarity that prevents production surprises.
