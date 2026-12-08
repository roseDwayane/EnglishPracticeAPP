# Step 6 — Agile Seed Correction

> 將 Step 0 之 Agile Intuitive Seed 與本份 Step 6 之實際排程 diff 留檔。

---

## Step 0 原始 Agile Seed

> 6 sprint 完成

---

## Step 6 修正

- **Refined**：Step 0 預測 6 個 sprint；Step 6 實際排為 **5 個 sprint**（4 個工作 sprint + 1 個收尾 sprint），共 10 週。理由：
  - Sprint 1 把 domain 層 + S1 PoC 合併
  - S1 / S2 各占 1.5 個 sprint（PoC 半個 sprint + 完整實作 1 個 sprint）而非各占 1.5 個 sprint × 2 = 3 個 sprint
  - S3 / S4 體量小（純函式 + 協調器），可在同一個 sprint 4 內串完
  - 收尾 sprint 5 同時是緩衝；若 sprint 1–4 任何一個出現 scope creep，可吸收 1 個 sprint 的延誤

- **Confirmed**：「sprint」之輕量基調與 L0 一致；2 週/sprint、單人開發、無正式 ceremony。

- **Overturned**：無。Step 0 Seed 僅給總 sprint 數估計，未指定 cadence、ceremony、feedback loop；本步驟屬補充而非翻案。

---

## 級別決策摘要

| 項目 | Step 0 Seed 隱含 | Step 6 確認 |
|---|---|---|
| Sprint 長度 | 未指定 | 2 週 / sprint |
| 總 sprint 數 | 6 | 5（含 1 個收尾） |
| Ceremony 重量 | 輕（單人）| 4 個自我 hook（kickoff / pulse / review / retro），總時 < 2 小時 / sprint |
| Feedback loop | 未指定 | BDD 通過率 + dogfood + backlog 調整 3 條 |
| 緩衝 | 未指定 | 2 週（10 週 vs. 12 週 budget）|

---

## 對應 step3 / step4 的對齊檢查

- 與 `step3_ddd_model.md` § Phase B 之 2 BC 對齊：每個 story 的 sprint 排程都標註其所屬 BC（BC1: S1, S2；BC2: S3, S4）。
- 與 `step4_sdlc_dod.md` § 三 健康度指標基線之 5 條閾值對齊：Sprint 5 之達標條件直接引用該 5 條。
- 與 `step4_interface_contracts.md` § Phase B 之 4 個 use case 對齊：每個 story 之 sprint 任務皆對應到 Phase B 之合約簇之一。

---

## 後續訊號

- 若 sprint 1 結束時 S1 PoC 沒跑通單欄 PDF，**不**展延 sprint；改成在 sprint 2 kickoff 重評 S1 拆分（可能拆出「文字抽取」與「heading 偵測」兩個更小 story → 重跑 `implement-userstory`）。
- 若 sprint 3 結束時 S2 figure 對 caption < 80% 1:1 對應率，視為 [[P_pdf_layout]] 之 figure region 偵測超出 L0 範圍 → 觸發 step3 § Phase F T1.3（測試脆弱），考慮升 L1。
