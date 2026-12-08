# Unplug Test Checklist

10 thought-experiments to stress-test the Onion design. Walk through them in Phase D; concrete answers go into `step2_dependency_check.md`.

The format is: ask "what if I unplug X?" — if the answer reveals tight coupling, you've found an Onion violation.

## The 10 questions

### 1. 拔掉資料庫
若把 PostgreSQL 換成純記憶體 `dict`，Domain 層的單元測試還能跑嗎？

**Expected**: Yes — Domain tests don't touch the DB at all. If "No", Domain is leaking through to persistence.

### 2. 拔掉外部 API
若把 Stripe / HuggingFace Hub / wandb 換成假回應，Application 層的 use cases 還能執行嗎？

**Expected**: Yes — Application calls through ABCs, not concrete clients. If "No", Application has bypassed its own abstraction.

### 3. 拔掉 UI / Web API
若把整個 Web API 拔掉，改成只能從 CLI 呼叫 use cases，Application 層需要改寫嗎？

**Expected**: No — Application doesn't know about HTTP. If "Yes", HTTP concerns have leaked into the wrong layer.

### 4. 拔掉框架本身
若把 PyTorch 換成 JAX (or Django 換成 FastAPI, or React 換成 Vue), Domain 層需要改寫嗎？應用層呢？

**Expected**: Domain — No. Application — No. Adapters / Frameworks layer — Yes (that's where the change isolates). If "Domain has to change", framework dependency leaked inward.

### 5. 拔掉一半的資料來源
若 6 個 EEG 語料中有 2 個下載連結失效，Domain 層的測試還能跑嗎？

**Expected**: Yes — Domain tests use fixtures, not real downloads. If you need real downloads to test Domain, that's a violation.

### 6. 拔掉 GPU
若把訓練從 GPU 換成 CPU，Domain 層的單元測試還能跑嗎？

**Expected**: Yes — Domain doesn't know about CUDA. If GPU is required even for unit tests, something's wrong.

### 7. 拔掉 wandb / 觀測層
若把所有 wandb logging 拔掉，Use Cases 還能執行嗎？

**Expected**: Yes — logging is cross-cutting and lives in Adapter or as a decorator. If Use Cases call `wandb.log` directly, that's framework leakage.

### 8. 拔掉 auth
若把使用者 auth 假設為 "everyone is admin"，Use Cases 還能驗證嗎？

**Expected**: Yes — auth is an Adapter concern (gateway / middleware), not a Domain rule. Domain might know "this action requires admin" as a rule, but doesn't check identity.

### 9. 拔掉 caching
若把所有 Redis cache 移除（每次重算），系統還能正確（非高效）執行嗎？

**Expected**: Yes — caching is performance, not correctness. If correctness depends on cache, Adapter and Domain are entangled.

### 10. 拔掉 i18n
若把所有 multilingual support 換成只能英文，Domain 層需要改寫嗎？

**Expected**: No — language is presentation. If business rules embed strings, refactor to use enum / canonical IDs.

## How to record the answers

In `step2_dependency_check.md`:

```markdown
## 拔除插頭測試（Unplug Test）

### Q1: 拔掉資料庫
**答**: 是 — Domain 層僅 import `dataclasses` 與 `numpy`，所有持久化透過 `usecase/abstract_repo.py` 之 ABC。記憶體 `dict` 實作可作為 fake repo 注入 Use Case 測試。
**證據**: `domain/*.py` 之 import 皆通過 D1 依賴規則檢查；無 `pgsql` / `sqlalchemy` 出現。

### Q2: 拔掉外部 API
**答**: 是 — ...

### ...
```

## When the answer is "No"

Don't ignore it. A "No" means you've identified an Onion violation. Two responses:

1. **Refactor the design (preferred)**: rename / split / extract until the answer becomes "Yes"
2. **Accept and document (pragmatic)**: if refactoring is genuinely too costly for the project's scale, write the trade-off in `step2_architecture_layers.md` § Trade-offs. Make the violation EXPLICIT so future readers see it.

What you cannot do: pretend the answer is "Yes" when it isn't. Cargo-cult Onion is worse than honest non-Onion.

## When to skip individual questions

Not every question applies to every project:

- Frontend projects: skip Q5 (data sources), Q6 (GPU)
- Pure CLI tools: skip Q3 (UI), Q8 (auth)
- Notebooks / research scripts: skip Q9 (cache), Q10 (i18n)

But always run **Q1 (DB) + Q2 (external API) + Q4 (framework)** — those three catch the vast majority of leakage patterns.
