# Step 6 — Sprint Plan + Story Sequencing + Iteration Cadence（SAPL-EEG）

> **上游來源**：`step0_three_dim_decomposition.md` § Agile Seed + `step1_user_stories.md`（8 story / INVEST 評分）+ `step1_use_cases.md`（4 UC，含子 Story 拆解 Story 1.1–1.4 / 2.1–2.4 / 6.1–6.3 / 8.1–8.4）+ `step4_sdlc_dod.md`（5 階段 SDLC 矩陣 + 28 deliverables + DoD 量化門檻 + 5 健康度指標）
> **Knowledge 鎖定**：`step0_knowledge_anchors.md` 35 張卡片（13 張 score=3）
> **DDD 級別**：L1（per `step0_implement_session.json::ddd_level`）
> **日期**：2026-05-24
> **產出語言**：繁體中文（Rule 6）
> **規則底線**：本步驟僅產出 Sprint Plan + Story Sequencing + Iteration Cadence + Step 0 Agile Seed 修正；不產出程式碼（Rule 1）；不產出測試金字塔細節（屬 Step 5）

---

## 摘要

| 項目 | 數值 |
|------|------|
| Sprint 長度 | 2 週 |
| 總 Sprint 數 | 14 sprint（28 週 ≈ 6.5 月主工程期）+ 寫作/修訂 6 sprint（12 週）→ 共 **20 sprint** |
| Epic 數 | 3（E1 資料工程 / E2 預訓練 + 消融 / E3 評估 + 部署 + 寫作） |
| 可排程 Story 數 | 19（4 個 step1 未升級 Story + 15 個 UC 子 Story） |
| 主關鍵路徑長度 | 1.1 → 1.2 → 1.3 → 1.4 → 8.1 → 8.2 → 8.3 → 3 → 2.1 → 2.2 → 2.3 → 5（主 BLEU-1）→ 6.1 → 6.2 → 6.3 → 4 → 7 |
| 預訓練 H100h 預算 | 3 × 700h = 2100 H100h（主結果 + 主消融 + 後備） |
| 寫作目標 | NeurIPS / ICLR / Nature Machine Intelligence（per step8 §Timeframe） |

---

## Phase A — Sprint 0：先導期（Pre-Sprint Spike / 風險緩解）

> **規則**：高 E（不確定性高）之子 Story 應於 Sprint 0 啟動 spike 以收斂未知；本專案 E≤2 之來源為 UC-8（GRL）與 UC-2.1 小規模煙霧。

| Sprint 0 工作 | 上游錨點 | 產出 | 為何放 Sprint 0（非正規 sprint） |
|---------------|----------|------|-----------------------------------|
| **Spike 0.1**：6 語料 IRB / license 確認 + 鏡像可用性檢核（含 [[P152_TUEG]]） | UC-1 §Preconditions | 6 條 corpus availability 報告 + 可下載性確認 | 阻塞 UC-1 全部子 story；不能在正規 sprint 內排 |
| **Spike 0.2**：H100 cluster 配額確認 + DeepSpeed / FSDP 環境煙霧（mock 訓練 1K step） | UC-2 §Preconditions + 步驟 0 之 R3（預算硬上限） | cluster handshake OK 紀錄 + 環境 reproducibility 報告 | 阻塞所有預訓練 sprint；E=2 的核心未知必須先收斂 |
| **Spike 0.3**：Whisper-Forced-Aligner 多語對齊管線之 1 語料試片（confidence 分布勘查） | UC-1 §Open Questions + Story 1.3 | 對齊器是否需 fine-tune 之 go/no-go 決議 | 直接影響 UC-1 之策略選擇 |
| **Spike 0.4**：[[P135_LaBraM]] / [[P144_NeuroLM]] / [[P123_CBraMod]] 三基準於自家環境之煙霧復現（10K 樣本子集） | Step 4 §Phase A 系統測試 + Story 5 §Scenario 2 | 基準 reproducibility 報告（若有差距 → 觸發 Story 5 §EF-2 措辭） | 防止 sprint 14 才發現基準復現問題 |

**Sprint 0 長度**：2 週（與正規 sprint 等長），但**不承諾 story delivery**；僅以 spike notes / decision logs 為產出。Sprint 0 結束時於 CP gate 決議：若 Spike 0.1 / 0.2 任一不通過，整體計畫進入「降規模 vs 補資源」分歧。

---

## Phase B — Sprint 1–4：Epic E1 資料工程（含 UC-1 之 Story 1.1–1.4 + UC-8 之 Story 8.1）

### Sprint 1（Week 1–2）

| Story | 來源 | INVEST S / E | 規模估計 | 上游依賴 | DoD（per Step 4 §Phase A 需求工程 + 系統測試）|
|-------|------|--------------|----------|----------|-------------------------------------------------|
| **Story 1.1** — 6 語料下載 + 儲存佈建 + dedup cache | UC-1 拆解 | 4 / 3（自 UC-1 拆解後 S 提升） | 1 sprint | Sprint 0 Spike 0.1 完成 | 6 語料皆有 SHA256；dedup cache 命中率報表存在；leakage 測試占位（Story 1.4 才完整） |
| **Story 1.2**（並行起頭）— Resample + 64 ch 對齊工具庫 v0 | UC-1 拆解 | 3 / 3 | 1 sprint | 與 Story 1.1 部分並行（任一語料下載完成即可開工具庫） | resample 工具庫單元測試 ≥ 80% 行覆蓋；於 1 語料上完成 256 Hz / 64 ch 轉換 |

**Sprint 1 目標**：「6 語料中至少 3 個語料完成原檔下載 + resample/64ch 對齊工具庫 v0 可在 1 語料端到端跑通」。

### Sprint 2（Week 3–4）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 1.2 收尾** — Resample + 64ch 對齊全 6 語料 | 0.5 sprint | 6 語料皆通過 resample；channel interpolation confidence 寫入 metadata（UC-1 §AF-2） |
| **Story 1.3** — Whisper-Forced-Aligner phoneme-onset 管線 | 1 sprint（但本身 S≈2，可能跨 sprint） | 對齊 confidence ≥ 0.7 的 segment ≥ 90% phoneme-onset coverage；< 0.7 之 segment 標 `low_align_conf=true`（UC-1 §EF-2） |

**並行**：**Story 8.1**（GRL 排程器 + 多策略支援）此處啟動，由 ML infra 協作者主導，與資料工程線並行（不擋路）。

### Sprint 3（Week 5–6）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 1.3 收尾** | 0.5 sprint | 6 語料中含語音音軌之語料皆完成對齊；無語音之語料於 manifest 標 `phoneme_annotation="absent"`（UC-1 §AF-1） |
| **Story 1.4** — Subject-level split + leakage 防護單元測試 | 0.5 sprint | `split_manifest.json` 三段 subject_id 兩兩交集為空（CI 自動斷言）；`SubjectLeakageError` 於人為注入 fixture 100% 觸發（per Step 4 §Phase A 系統測試 DoD） |
| **Story 3**（並行起頭）— 通道彈性 adapter v0 | 1 sprint（S=3 / E=3） | adapter 載入 mock 骨幹後對 16/23/64/128 ch padded batch 可前向；4D-positional 對照組可切換 |
| **Story 8.1 收尾**（並行） | 0.5 sprint | 排程器 linear / cosine / manual 三策略單元測試全綠；schedule curve 可視化於 W&B |

### Sprint 4（Week 7–8）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 3 收尾** | 0.5 sprint | 通道遺失位置之梯度貢獻為 0（Scenario 1 單元測試）；對照組 embedding 差異 cosine < 0.95（Scenario 2） |
| **Story 8.2** — Loss-curve 監控器 + 告警 schema + Slack/Email webhook | 1 sprint（S=4） | 模擬訓練（小骨幹 + 假資料）注入 NaN / 爆炸後告警事件 100% 觸發；MTTR（事件發出 → 暫停 + checkpoint）模擬下 < 1 小時（per Step 4 §Phase C 健康度指標） |
| **Story 8.3**（並行起頭）— 整合進預訓練 + 健康 baseline 蒐集 | 0.5 sprint | 對「健康」訓練（無對抗損失版本）跑 5K step 蒐集梯度 norm / 餘弦相似度 baseline；偵測閾值是否需放寬有實證依據 |

**Sprint 4 結束 CP gate**：UC-1 全四子 story（1.1–1.4）通過 + Story 3 v1 通過 + UC-8 之 Story 8.1 / 8.2 通過 + Story 8.3 baseline 已蒐集 → 允許進入 Sprint 5 主預訓練啟動。

---

## Phase C — Sprint 5–11：Epic E2 預訓練 + 消融（UC-2 主結果 + UC-6 消融 + UC-8 收尾）

### Sprint 5（Week 9–10）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 2.1** — 骨幹 + 三損失模組整合 + 小規模煙霧（~30M params, 10K samples） | 1 sprint（S=3 / E=3 自 UC-2 拆後） | 小規模骨幹於 10K 樣本上跑 ≥ 1 epoch；三損失曲線非 NaN；GRL 與 L_mask 梯度餘弦相似度未持續 < -0.5（per UC-2 §EF-2 預判） |
| **Story 8.3 收尾**（並行） | 0.5 sprint | 健康 baseline + 偵測閾值定稿；與 Story 2.1 整合測試 |

### Sprint 6（Week 11–12）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 2.2** — 4×H100 distributed training pipeline 配置 + checkpoint IO | 1 sprint（S=3） | distributed training 之 elastic reshard（UC-2 §AF-1）測試通過；checkpoint 寫入失敗 3 次重試 + 備援路徑（UC-2 §EF-3）測試通過；4 節點 mock 訓練 1K step 不掉線 |

### Sprint 7–9（Week 13–18）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 2.3** — 主結果 700 H100h 運行 | 3 sprint（S=2，跨 ≥3 sprint） | ≤ 700 H100h 完成 ≥ 1 epoch；三損失曲線無 NaN / 無爆炸事件未恢復；checkpoint 含 weights + tokenizer + config 完整；`training_summary.json` 含實際 H100h / epoch / node_drops 事件（per Step 4 §Phase A 部署維運） |

**Sprint 7 開始時** UC-8 之 Story 8.4（false-positive 校正）以**背景進行**——隨主結果運行回饋持續調整告警閾值；不擋 sprint 結算。

### Sprint 10（Week 19–20）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 2.4** — 訓練後 sanity check（loss 曲線 / checkpoint 完整性 / 收斂指標） | 0.5 sprint | loss 曲線視覺化於 W&B run；checkpoint SHA256 與訓練紀錄一致（per Step 4 §Phase A 部署維運 SHA256 DoD）；收斂指標通過 |
| **Story 5**（並行起頭）— 跨受試者開放詞彙 BLEU-1 主結果評估 | 1 sprint（S=3 / E=3，但與 UC-6 啟動並行） | 評估管線於 held-out subject 集跑通；BLEU-1 較三基準（[[P135_LaBraM]] / [[P144_NeuroLM]] / [[P123_CBraMod]]）最佳值 ≥ 4 pp（假說 H1）；含 95% bootstrap CI n=1000 且 CI 下界仍高於最佳基準（per Story 5 §Scenario 1） |
| **Story 6.1**（並行起頭）— 消融排程器 + 策略 A/B 選擇邏輯 | 0.5 sprint | 排程器可依 H100 剩餘預算自動 / 半自動切換 A / B（per UC-6 §AF-1）；於 CP gate 由 PI 簽核策略選擇 |

### Sprint 11（Week 21–22）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 5 收尾** | 0.5 sprint | 主結果 BLEU-1 數值定稿；若 [[P135_LaBraM]] 復現低於原論文 ≥ 3 pp 則 footnote `reproduced_below_paper=true`（Story 5 §EF-2）；論文 §Main Result 段落措辭採保守原則 |
| **Story 6.2** — 3 組 leave-one-out 預訓練運行（依 Story 6.1 策略 A 或 B） | 1 sprint（含跨 sprint 12 之部分執行；S=2 來自 UC-6 拆解） | 3 組 leave-one-out run 完成；各 run 之 loss 曲線非 NaN；不收斂 run 標 `did_not_converge=true`（UC-6 §AF-2） |

---

## Phase D — Sprint 12–14：Epic E3 評估 + 部署（UC-6 收尾 + Story 4 + Story 7）

### Sprint 12（Week 23–24）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 6.2 收尾** | 0.5 sprint | 3 組消融全數完成或標記不收斂 |
| **Story 6.3** — 對照表 + CI + 視覺化 | 0.5 sprint | `ablation_table.csv` 4 列 × 多指標 + 95% bootstrap CI；`ablation_plot.png` bar+error bar；EF-1（結果與假說相反）若觸發則 Discussion 章節記錄並修正主張 |
| **Story 4**（並行起頭）— 發佈可微調之 SAPL-EEG 檢查點 | 1 sprint（S=4 / E=4，原 Step 1 故事） | HuggingFace Hub repo `sapl-eeg/main` 含 weights + config + `fine_tune_example.py` + README；SHA256 + 訓練 H100h + 語料清單 + 授權聲明 100% 達標（per Step 4 §Phase A 部署維運 DoD） |

### Sprint 13（Week 25–26）

| Story | 規模 | DoD |
|-------|------|-----|
| **Story 4 收尾** | 0.5 sprint | 第三方執行 `from_pretrained("sapl-eeg/main")` 於 CI 中自動化煙霧測試（含 1 step fine-tune）；載入時間 ≤ 5 分鐘（Story 4 §Scenario 2 + Step 4 部署維運 DoD） |
| **Story 7** — BCI-IV-2a / TUH 泛化 + Brain4FMs 切分相容 | 1 sprint（S=3 / E=3） | 結果 JSON 之 `subject_id` 100% 對應 [[P118_Brain4FMs]] 2026 切分（Step 4 部署維運 + Step 3 invariant 4 of `EvaluationRun`）；Cohen's κ 較最佳 LEM 基線高 ≥ 2 pp（Story 7 §Scenario 2，次要結果） |

### Sprint 14（Week 27–28）

| Story / 工作 | 規模 | DoD |
|--------------|------|-----|
| **Story 7 收尾 + 部署 runbook 文件** | 0.5 sprint | 部署 runbook + 回滾步驟 + SHA256 驗證 SOP 完整；HF Hub repo 零停機 rollback window ≥ 24 小時演練通過（Step 4 部署維運） |
| **CP5 gate**：論文撰寫 readiness review | 0.5 sprint | 全部 Step 1 8 story / 4 UC 之 Gherkin scenario ≥ 20 個 BDD scenarios 全綠；17 invariant negative tests 全綠；5 健康度指標全部合格閾值內（per Step 4 §Phase C） |

---

## Phase E — Sprint 15–20：寫作 + 修訂（與工程脫鉤；目標 NeurIPS / ICLR / Nature Machine Intelligence）

| Sprint | 工作 | DoD |
|--------|------|-----|
| Sprint 15–16 | 主稿 §Method / §Experiments 撰寫 + 圖表整合 | 主稿 v1 完成，含主結果表 + ablation table + Brain4FMs 比較表 |
| Sprint 17 | 主稿 §Introduction / §Related Work / §Discussion / Limitation 撰寫 | 主稿 v2 完成；Story 5 §EF-2 與 UC-6 §EF-1 之保守措辭已落實 |
| Sprint 18 | 內部審稿 + 顧問回饋 | 主稿 v3；無 unresolved P0 / P1 reviewer comment |
| Sprint 19 | 投稿 + supplementary（含 HuggingFace repo 連結 + reproducibility checklist） | 投稿完成；reviewer reproducibility checklist 全勾選 |
| Sprint 20 | 後備（rebuttal 預備 / 重訓 last-mile） | 視 reviewer 回應而定 |

---

## Phase F — Story Sequencing（依賴有向圖 + 關鍵路徑）

### F.1 — Story 級依賴有向圖（節點 = story / 子 story；邊 = 「必須完成於……之前」）

```
                       Sprint 0 Spikes（0.1 IRB / 0.2 cluster / 0.3 aligner / 0.4 baseline 復現）
                                            ↓
                                 ┌──────────┴──────────┐
                                 ↓                     ↓
                            Story 1.1            Story 1.2（並行起頭）
                                 ↓                     ↓
                            Story 1.2 收尾 ←──────────┘
                                 ↓
                            Story 1.3 ──────────── Story 8.1（並行，infra 線）
                                 ↓                     ↓
                            Story 1.4              Story 8.2
                                 ↓                     ↓
                            Story 3（adapter） ←  Story 8.3 ── baseline 蒐集
                                 ↓                     ↓
                                 └──────┬──────────────┘
                                        ↓
                                  Story 2.1（小規模煙霧）
                                        ↓
                                  Story 2.2（distributed 配置）
                                        ↓
                                  Story 2.3（700 H100h 主結果）   ← Story 8.4 背景進行
                                        ↓
                                  Story 2.4（sanity check）
                                        ↓
                          ┌─────────────┴─────────────┐
                          ↓                            ↓
                   Story 5（主 BLEU-1）         Story 6.1 / 6.2 / 6.3（消融）
                          ↓                            ↓
                          └──────────┬─────────────────┘
                                     ↓
                              Story 4（HF Hub 發佈）
                                     ↓
                              Story 7（BCI-IV-2a / TUH 泛化）
                                     ↓
                              Sprint 15–20 寫作 + 投稿
```

### F.2 — 主關鍵路徑（Critical Path）

**節點序列**：

`Spike 0.1 → 1.1 → 1.2 → 1.3 → 1.4 → 2.1 → 2.2 → 2.3（700 H100h）→ 2.4 → 5（BLEU-1）→ 4 → 寫作`

**長度（sprint）**：1（Spike 0）+ 1（1.1）+ 1（1.2 部分跨）+ 1（1.3）+ 0.5（1.4）+ 1（2.1）+ 1（2.2）+ 3（2.3）+ 0.5（2.4）+ 1（5）+ 0.5（4）+ 4（寫作主軸）= **~14.5 sprint** 主路徑

**最高風險節點**（任一延遲 → 整體後推）：
1. **Story 2.3（主結果 700 H100h）**：3 sprint 連續，[[P144_NeuroLM]] GRL 不穩定先例 → 已由 Sprint 0 Spike 0.2 + UC-8 三子 story 緩解
2. **Story 1.3（Whisper-Forced-Aligner）**：對齊器是否需 fine-tune 之 go/no-go 由 Sprint 0 Spike 0.3 預先決議
3. **Story 5（主 BLEU-1 達 ≥ 4 pp）**：若未達門檻 → 假說 H1 失敗 → 退到 EF-2 保守措辭並可能觸發 Story 2 重啟（後備預算）

### F.3 — 並行支線（Off-Critical-Path）

- **Adapter 線**：Story 3 與 UC-8 之 8.1 / 8.2 / 8.3 在 Sprint 2–4 並行進行（ML infra 協作者主導），不擋資料工程主線
- **消融線**：Story 6.1 / 6.2 / 6.3 在 Story 5 完成主結果之後啟動，與 Story 4 部署 sprint 並行
- **泛化線**：Story 7 在 Story 4 發佈後即可起跑；與寫作 sprint 部分並行
- **背景線**：Story 8.4（false-positive 校正）整個 Sprint 7–13 背景進行，不結算為 sprint deliverable

---

## Phase G — Iteration Cadence（每 sprint 之回饋鉤點）

| Cadence 元件 | 設計 |
|--------------|------|
| **Sprint 長度** | 2 週（雙週 sprint，配合學術研究節奏與 H100 預約週期） |
| **Sprint Planning** | 每 sprint 第 0 天 1.5h：PI + Lead Engineer + ML infra 協作者；確認本 sprint backlog + DoD（per Step 4 §Phase A 對應階段 DoD） |
| **Daily Standup** | 工作日早 15min（async slack standup 形式，配合跨時區協作） |
| **Sprint Review** | 每 sprint 第 14 天 1h：示範 deliverable + 對齊 DoD；以 W&B run 連結 / BDD scenario 全綠截圖 / CI artifact 為產出證據 |
| **Sprint Retrospective** | 每 sprint 第 14 天 0.5h：以「Start / Stop / Continue」三欄記錄；retrospective notes 累積於 `30_Implement/20260524_sapl-eeg/retrospectives/` |
| **BDD pass rate 看板** | 每 sprint review 必檢：當前 20+ BDD scenarios 全綠率 ≥ 90%；若 < 90% 進入 sprint backlog 緊急修補 |
| **使用者回饋通道** | PI + 1 位資深 ML infra 協作者（per Step 4 §Phase A ARB 機制）於每 sprint review 提供回饋；H100 cluster 管理者於 Sprint 7 / 8 / 9 主結果運行時提供即時預算回饋 |
| **Backlog 調整規則** | 若 sprint velocity 連續 2 sprint 偏離計畫 ≥ 30% → CP gate 重新評估範圍；若 critical path story 延遲 ≥ 1 sprint → 觸發後備預算 / 降規模選項分歧 |
| **健康度指標檢視** | 每 sprint review 必檢 Step 4 §Phase C 之 5 指標：Domain unit test 時間 < 5s / Mock=0 / CI < 15min / GRL MTTR < 1h（自 Sprint 7 起）/ HF Hub SLA ≥ 99.9%（自 Sprint 12 起） |

---

## Phase H — Step 0 Agile Seed 修正（Seed Correction）

### H.1 — Step 0 Agile Seed 原文摘錄（`step0_three_dim_decomposition.md` §Agile Seed）

> 預估 12 個月 ÷ 2 週 sprint ≈ **26 sprints**，主軸三大 epic：E1 資料工程（sprint 1–4）、E2 預訓練與消融（sprint 5–18，含 3 次 700 H100h 運行各佔 ~4 sprints）、E3 微調 + 評估 + 寫作（sprint 19–26）。主要 story 依賴鏈：「音素對齊就緒 → 三目標聯合可訓 → 主結果產出 → 消融結果產出 → 泛化檢驗」為單線關鍵路徑（critical path），任一前序若延遲將整體後推。

### H.2 — 與 Step 6 定稿之差異對照

| Step 0 Seed 主張 | Step 6 定稿 | 差異判定 | 修正理由 |
|------------------|-------------|----------|---------|
| 26 sprints（12 個月） | **20 sprints**（含 Sprint 0 先導 + 14 工程 + 6 寫作；約 10 個月） | **Refined** | 將原本 sprint 5–18（14 sprint）之三次預訓練運行精簡為「主結果 700h（3 sprint）+ 消融 700h（2 sprint）+ 後備 700h 不單獨排程而以背景緩衝」。消融策略允許 B（低樣本子集），實際 H100h 不需三倍主結果 |
| E1 = sprint 1–4 | **Sprint 0（先導）+ Sprint 1–4（資料工程）** | **Refined** | 引入 Sprint 0 先導期是 Step 0 未涵蓋之必要設計：6 語料 IRB / cluster 配額 / 對齊器試片 / 基準復現皆為 E≤2 之未知，需 spike 收斂而非塞入正規 sprint。`step0_implement_session.json::step1_escalated_use_cases: 4` 之 UC-1 / UC-2 / UC-8 已暗示此風險 |
| E2 = sprint 5–18（14 sprint） | **Sprint 5–11（7 sprint）**：含主結果 3 + 主消融 2 + 評估 + 啟動部署 | **Refined** | UC-6 §AF-1（消融策略 B）允許低樣本子集消融以省 H100h；step8 §R3 預算硬上限亦支持此精簡 |
| E3 = sprint 19–26（微調 + 評估 + 寫作） | **Sprint 12–14（工程收尾）+ Sprint 15–20（寫作 + 修訂）** | **Refined** | 將「微調 + 評估」與「寫作 + 修訂」拆為兩階段：工程收尾須完整 BDD + 部署 DoD 達標才進入寫作；寫作本身與工程脫鉤（per `implement.md` 之健康 CI/CD 規範） |
| 「單線關鍵路徑」 | **主路徑 + 多條並行支線**（adapter / 消融 / 泛化 / 背景 8.4） | **Overturned** | Step 0 過度簡化為單線；實際 Story 3（adapter）與 UC-8（GRL）三子 story 可於 Sprint 2–4 並行進行（不同 owner：ML infra 協作者 vs PI），且 Story 7（泛化）與 Story 4（部署）與寫作 sprint 部分並行。**單線主張為幻覺，已推翻** |

### H.3 — Seed 對照統計

- **Confirmed**（保留）：3 epic 結構（E1 / E2 / E3 名稱）+ 2 週 sprint 長度 + critical path 之核心 story 順序（資料 → 預訓練 → 主結果 → 消融 → 泛化）
- **Refined**（修正）：總 sprint 數（26 → 20）+ E1 範圍（增 Sprint 0）+ E2 範圍（14 → 7 sprint）+ E3 拆為工程收尾 + 寫作兩階段
- **Overturned**（推翻）：「單線關鍵路徑」之過度簡化主張（實際為主路徑 + 並行支線多線結構）

→ 已將本節差異追加記錄於 `_seed_corrections.md` §「Agile Seed → step6_sprint_plan.md」（依 implement.md 自我修正規約）。

---

## Phase I — 自我掃描

### I.1 — Sprint Plan 規則自檢

- ✅ **每 story 皆引用上游 Step 1 / Step 4 artifact**：全 19 個可排程 story 皆出自 `step1_user_stories.md`（4 個未升級）或 `step1_use_cases.md` 拆解（15 個子 story），無新發明 story
- ✅ **每 sprint 之 DoD 100% 對應 Step 4 §Phase A 之階段 DoD 或 Step 1 之 Gherkin scenarios**：無「sprint 結束」之模糊措辭
- ✅ **Sprint 長度 + cadence 元件齊全**：sprint length / planning / standup / review / retro / BDD pass rate / 使用者回饋通道 / backlog 調整規則 / 健康度指標檢視九元件齊備
- ✅ **L1 規模對齊**：未引入 L2 之 multi-team scaling / SAFe / LeSS 等 over-engineering；ARB 由 PI + 1 位資深協作者兼任（per Step 4 §Phase A 系統設計）
- ✅ **Step 0 Agile Seed 比對完成**：Confirmed / Refined / Overturned 三類差異齊全；推翻「單線關鍵路徑」之 Seed 主張已記錄
- ✅ **無新增量化閾值**：本 step 之數值（20 sprint / 14 工程 / 6 寫作 / 主路徑 14.5 sprint / 預算 3×700h 等）皆來自 step0 / step1 / step4 之既有錨點或 step8 假說範圍（見 H.2 對應理由）

### I.2 — 範圍劃界

| 是否落入其他 Step territory？ | 本檔處置 |
|------------------------------|---------|
| 測試金字塔細節（Domain / Application / Adapter / Framework 各層覆蓋率配比） | **未產出**（屬 Step 5） |
| CI/CD pipeline topology 細節 | **未產出**（屬 Step 5） |
| 監控 dashboard 設計 | **未產出**（屬 Step 5） |
| 程式碼骨架 | **未產出**（Rule 1） |
| Bounded Context 邊界調整 | **未產出**（屬 Step 3 territory） |

→ **範圍守界結論**：本步驟僅產出 Sprint Plan + Story Sequencing + Iteration Cadence + Step 0 Agile Seed 修正，未越界。

---

## Phase J — Session JSON 更新提示

下游將更新 `step0_implement_session.json::current_step` 至 6，並追加：

```json
{
  "current_step": 6,
  "step6_sprint_length_weeks": 2,
  "step6_total_sprint_count": 20,
  "step6_engineering_sprint_count": 14,
  "step6_writing_sprint_count": 6,
  "step6_pre_sprint_0_spike_count": 4,
  "step6_epic_count": 3,
  "step6_schedulable_story_count": 19,
  "step6_critical_path_length_sprints": 14.5,
  "step6_seed_confirmed_count": 5,
  "step6_seed_refined_count": 4,
  "step6_seed_overturned_count": 1,
  "step6_completed_at": "2026-05-24T00:00:00+08:00"
}
```

---

→ **接續**：CP6 通過後，Step 6 已為 SAPL-EEG 提供完整 sprint backlog（Sprint 0 先導 + Sprint 1–14 工程 + Sprint 15–20 寫作 + 投稿）；可進入實際 execution 階段，並依 Phase G 之 iteration cadence 與 H.2 / H.3 之 seed correction 規範持續校準。
