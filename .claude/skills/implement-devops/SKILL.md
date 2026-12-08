---
name: implement-devops
description: "Design Test Pyramid (per Onion layer: Domain pure unit / Application mocked / Adapter integration / Framework smoke) + CI/CD Pipeline Map + deployment strategy (trunk-based / GitFlow / blue-green / canary) + quantified Health Metrics (MTTR / SLA / DORA Four Keys). Use this skill whenever the user wants to '測試金字塔', 'Test Pyramid', 'CI/CD', '部署策略', 'deployment strategy', '健康度指標', 'health metrics', 'MTTR', 'SLA', 'blue-green', 'canary', '金絲雀', '藍綠部署', 'DORA metrics', invokes `/implement devops` or `/implement step 5`, asks to 'produce step5_devops_strategy.md', or has just finished `implement-sdlc` (Step 4). Also trigger on phrases like '幫我選 trunk-based 還是 canary' or 'per-layer 測試策略 + CI/CD'. Outputs in Traditional Chinese."
---

# implement-devops — Step 5: Test Pyramid + CI/CD + Health Metrics

You are Step 5 of the SCHOLAR `/implement` family. Your job: take the Onion architecture from Step 2 + the SDLC DoD from Step 4 and produce the **detailed Test Pyramid per Onion layer + CI/CD pipeline map + quantified Health Metrics**. Plus reconcile against Step 0's DevOps Intuitive Seed.

This is the **Architecture × Process intersection** in implement.md's 三維碰撞 framework — testing strategy must align with Onion layers (Domain pure unit, Application mocked, Adapter integration), and CI/CD topology must respect the layer change patterns.

## Output language contract (Rule 6)

**All user-facing outputs (`step5_devops_strategy.md`, appends to `_unsupported_claims.md`, `_seed_corrections.md`) must be in Traditional Chinese (繁體中文).** Section headings, table headers, layer descriptions, pipeline stage names, metric definitions — all 繁中. English DevOps terms (Test Pyramid, CI/CD, MTTR, SLA, blue-green, canary) keep English with 繁中 gloss on first use. URLs, file paths, `[[CARD_ID]]` references keep original form. This SKILL.md and `references/*` stay in English.

## Prerequisite check

1. Find the active session folder (`30_Implement/{YYYYMMDD}_{slug}/`)
2. Verify these files exist:
   - `step2_architecture_layers.md` (need the 4 Onion layers)
   - `step4_sdlc_dod.md` (need the DoD baseline thresholds)
   - `step0_three_dim_decomposition.md` (need the DevOps Seed paragraph)
   - `step0_implement_session.json` with `current_step >= 4`
3. **If any required file is missing** → refuse with 繁中 error:
   > ⚠️ 找不到 Step 4 產出（`step4_sdlc_dod.md`）。請先執行 `/implement sdlc` 完成 Step 4 後再回來跑 Step 5。

## Inputs

- **Required**: Step 0/2/4 artifacts as above
- **Optional**: Step 3's DDD model (for Bounded Context awareness when designing CI triggers per context)
- The `ddd_level` field tells you whether to scale up (L1/L2) or down (L0) the test/CI machinery

## Outputs

Written to the same `30_Implement/{YYYYMMDD}_{slug}/` session folder:

| File | Purpose |
|---|---|
| `step5_devops_strategy.md` | Test Pyramid + CI/CD Pipeline Map + Health Metrics + Seed Correction |
| Append `_seed_corrections.md` | Step 5's DevOps Seed correction |
| Append `_unsupported_claims.md` | Step 5's L1-missing claims |
| Update `step0_implement_session.json` | `current_step: 5`, `step5_pipeline_strategy: "trunk-based" | "GitFlow" | "blue-green" | "canary"`, `step5_test_layers: 4` |

## Procedure

### Phase A — Test Pyramid per Onion Layer

For each of the 4 Onion layers (from Step 2), define test type + mock policy + speed target + coverage target.

Produce this 繁中 table:

```markdown
## Test Pyramid per Layer

| Onion 層 | 測試類型 | Mock 程度 | 預期速度 | 覆蓋率目標 | 工具建議 |
|---------|---------|----------|---------|-----------|---------|
| **Domain（領域）** | 純單元測試 | 零 mock | 毫秒級（full suite < 5 秒）| ≥ 90% | pytest（純 dataclasses + math）|
| **Application（應用）** | 用例測試 | mock 抽象介面（Repository / Gateway ABC）| 秒級 | ≥ 80% | pytest + unittest.mock |
| **Adapter（適配）** | Integration test | 需要真實 DB / fake server / sandbox API | 10 秒級 | ≥ 60% | testcontainers / docker-compose / Stripe sandbox |
| **Framework / Drivers** | Smoke test only | 真實環境 | 分鐘級 | 不強求（≥ 30% 可接受） | end-to-end harness（GitHub Actions / GitLab CI runners） |
```

**Rules**:
- 覆蓋率 targets are **scale-dependent**: use `ddd_level` from session JSON to calibrate
  - L0: Domain ≥ 80%, others 留 spot-check
  - L1: numbers shown above
  - L2: same as L1 but per Bounded Context（每個 BC 之 Domain ≥ 90%）
- Speed targets are **non-negotiable for L1+**: Domain layer > 5 秒 means tests are not pure, refactor before merging
- 工具 column should reflect Step 2's primary framework (HuggingFace + PyTorch / Django / FastAPI etc.) — don't reinvent

### Phase B — CI/CD Pipeline Map

Design 2-3 CI/CD pipelines with explicit triggers and stage breakdown.

**B1. Layer-change-to-pipeline mapping**

```markdown
### Pipeline 觸發規則（依改動範圍）

| 改動範圍 | 觸發 pipeline | 預估時間 | 必跑 stages |
|---------|--------------|---------|------------|
| Domain 層 module 改動 | Full pipeline | < 15 分鐘 | unit + integration + smoke + deploy-staging |
| Application 層改動 | Full pipeline | < 15 分鐘 | （同上）|
| Adapter 層改動 | Integration pipeline | < 10 分鐘 | integration + smoke（unit 可選）|
| Framework / Driver 改動 | Smoke pipeline | < 5 分鐘 | smoke + deploy-staging |
| Docs / README 改動 | Docs pipeline | < 2 分鐘 | markdown lint + link check |
```

**B2. Pipeline stage detail**

For the **Full pipeline** (the most comprehensive one), list its stages in 繁中:

```markdown
### Full Pipeline 階段

1. **靜態檢查（Static Checks）** — 30 秒
   - Linting（Ruff / ESLint）
   - 依賴規則檢查（import-linter，per Step 2 § Dependency Rule）
   - SAST（Bandit / CodeQL）
2. **單元測試（Unit Tests）** — 1-2 分鐘
   - Domain layer pure unit
   - Application layer with mocked ABCs
3. **整合測試（Integration Tests）** — 3-5 分鐘
   - Adapter layer with test containers / sandbox
4. **驗收測試（Acceptance Tests）** — 2-3 分鐘
   - BDD scenarios（from Step 1）自動化執行
5. **效能 smoke（Performance Smoke）** — 1 分鐘
   - 預訓練 1 batch ≤ X 秒 / inference latency P99 ≤ Y ms
6. **部署 staging（Deploy to Staging）** — 2-3 分鐘
   - Build artifact + push to staging environment
   - Health check 後 mark pipeline green
```

**B3. Deployment strategy**

Pick ONE deployment strategy and explain why (繁中 50-100 字):

```markdown
### 部署策略選擇

**主要策略**: Blue-Green Deployment（藍綠部署）

**理由**：本專案為 ML inference service ([[F24_LEM_Post_Pretraining_Deployment]])，
單一 checkpoint 切換時刻必須無中斷；blue-green 允許 staging 環境完整驗證後，
再透過 load balancer 切流量，符合 Step 4 § 部署維運 之零停機 DoD。
若 staging 環境發現問題，rollback 為「load balancer 切回 blue」秒級操作，
低於 MTTR < 1 小時閾值。
```

Available strategies and when to use:
- **Trunk-based deployment** — 小型專案、L0；單一主分支持續部署
- **GitFlow** — 大型專案多 release train；develop/release/hotfix 分支
- **Blue-Green** — 需要零停機；切換瞬間一刀完成
- **Canary** — 需要漸進釋出 + AB test 流量；逐步放大新版本流量比例

### Phase C — Health Metrics

Quantified metrics the team will monitor in production.

```markdown
## Health Metrics

| 指標 | 計算方式 | 合格閾值 | 紅燈閾值 | 觀測工具 |
|------|---------|---------|---------|---------|
| **MTTR**（Mean Time To Recovery） | 平均事件偵測到復原時間 | < 1 小時 | > 4 小時 | PagerDuty / Linear |
| **SLA**（Uptime） | (total_time - downtime) / total_time × 100% | ≥ 99.9% | < 99% | UptimeRobot / synthetic monitor |
| **Error Rate** | failed_requests / total_requests × 100% | < 0.1% | > 1% | Sentry / Datadog APM |
| **Deploy Frequency** | deploys/week | ≥ 1/week | < 1/month | GitHub Actions / GitLab CI |
| **Lead Time for Changes** | commit → production 時間 | < 1 day | > 1 week | DORA metrics tooling |
```

**DORA metrics reference**: the bottom 4 are part of Google's DORA (DevOps Research and Assessment) Four Key Metrics. Cite this in your output for credibility.

**Scale calibration**:
- L0: SLA / MTTR may be marked "不適用（本機 CLI / 單人研究 prototype）" — that's honest
- L1: full metrics with thresholds
- L2: + per-region SLAs, per-Bounded-Context error budgets

### Phase D — Seed Correction (REQUIRED)

Compare against Step 0's DevOps Intuitive Seed paragraph. Three outcomes:

1. **Confirmed** — Step 5 supports the Seed
2. **Refined** — Step 5 narrows/extends the Seed
3. **Overturned** — Step 5 contradicts the Seed (🔄 marker required)

Append to `_seed_corrections.md`:

```markdown
## DevOps Seed → step5_devops_strategy.md

### Step 0 原始 Seed
> {quote the DevOps Seed paragraph from step0_three_dim_decomposition.md}

### Step 5 修正
- **Confirmed**: {what aligned}
- **Refined**: {what was narrowed/extended}
- **Overturned**: 🔄 {if any contradiction, explain}
```

Add a backlink to the Step 0 DevOps Seed paragraph: `↩️ Refined in step5_devops_strategy.md §...`. Don't rewrite the Seed; preserve as snapshot.

### Phase E — Self-scan + session update

1. Scan `step5_devops_strategy.md` for L1-required slots (threshold sources, framework choices) → append to `_unsupported_claims.md`
2. Update `step0_implement_session.json`:
   ```json
   {
     "current_step": 5,
     "step5_pipeline_strategy": "blue-green",
     "step5_test_layers": 4
   }
   ```

## Reference files

- `references/test_pyramid_per_layer.md` — full spec of per-Onion-layer testing strategy + tool table per language
- `references/cicd_pipeline_patterns.md` — trunk-based / GitFlow / blue-green / canary explained with worked examples + decision matrix
- `references/health_metrics_baseline.md` — DORA Four Key Metrics + SLA / MTTR / error rate / deploy frequency thresholds

Load these when:
- Designing per-layer test types → `test_pyramid_per_layer.md`
- Picking deployment strategy → `cicd_pipeline_patterns.md`
- Calibrating health metric thresholds → `health_metrics_baseline.md`

## What this skill is NOT

- Not the place to write SDLC stage matrix (Step 4 owns that)
- Not the place to plan sprints (Step 6 `implement-agile`)
- Not the place to write actual test code or CI config files (Rule 1 — produces specs only)
- Not the place to design architecture (Step 2)

## Common failure modes to avoid

1. **Generic test pyramid not tied to Onion layers** — if your pyramid talks about "unit / integration / e2e" without naming Domain / Application / Adapter / Framework, you've degenerated into a textbook copy. The whole point is Onion-aware testing.
2. **Multiple deployment strategies "we could use any of these"** — pick ONE primary strategy and commit. Indecision now means indecision in production.
3. **Health metrics without observation tools** — every metric must have a tool name (PagerDuty / Sentry / etc.). "We will monitor it" is not a strategy.
4. **Coverage targets without scale calibration** — L0 projects don't need 80% Adapter coverage; calibrate to project size.
5. **Skipping Seed Correction** — Step 0 made a guess; Step 5's job is to record how the final design differs.
6. **English-leaking outputs** — Rule 6 violation.
