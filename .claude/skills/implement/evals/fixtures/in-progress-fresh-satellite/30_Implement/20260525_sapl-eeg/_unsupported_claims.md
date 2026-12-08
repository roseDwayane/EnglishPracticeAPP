# Unsupported Claims Log

> CP gate 會在每個 checkpoint 顯示此清單，請使用者三選一處置：**補卡** / **降級 L2 並寫推導** / **砍掉**。
> Severity：`L1-missing` = 應為 L1 但未錨定 Knowledge 卡；`L2-implicit` = 表面像 L1，實為 LLM 推導但未標明 derived-from。

| Step | Section | Claim (excerpt) | Severity | Disposition |
|------|---------|-----------------|----------|-------------|
| 0 | 三維拆解 §架構 | "Hugging Face Hub 或同等" 之權重公開釋出基礎建設選擇 | L1-missing | _(待 CP1 處置)_ |
| 0 | 三維拆解 §架構 | "Onion / Clean Architecture 視角" 分層的具體預設（純運算邏輯 vs 外部依賴） | L2-implicit | _(待 CP1 處置；Step 2 implement-architect 將以框架調查正式錨定，可暫保留為 L2 derived-from-general-clean-architecture-canon)_ |
| 0 | 三維拆解 §過程 | "pretrain 失敗的不可重啟性" 之 < 50K 樣本子集預驗證策略 | L1-missing | _(待 CP1 處置；可補卡至 Knowledge 之 DevOps / SRE 領域，或降級為 LLM 直覺) _ |
| 0 | DevOps Seed | "MTTR 目標為 pretrain 崩潰 4 小時內 resume" 之 4 小時門檻 | L1-missing | _(待 CP1 處置；此為 LLM 直覺數字，Step 5 implement-devops 將以 Health Metrics 正式給門檻) _ |
| 0 | DevOps Seed | "checkpoint 每 30 分鐘存一次" 之頻率 | L1-missing | _(待 CP1 處置；同上，Step 5 將正式給配方) _ |
| 0 | Agile Seed | "2 週 / sprint × 4 sprints" 之 sprint 長度 | L2-implicit | _(待 CP1 處置；Step 6 implement-agile 將以 INVEST 評分 + 關鍵路徑分析正式錨定) _ |

---

**目前共 6 條未錨定論述**：
- 2 條為 `L1-missing`（需補 Knowledge 卡或重寫）
- 4 條為 `L2-implicit`（多數可由 Step 2 / 5 / 6 後續正式錨定接管，但需於 CP1 由使用者明確同意「暫掛 L2，待下游步驟補實」）

**Disposition 三選一選項說明**：
1. **補卡**：在 `20_Knowledge/` 新增對應點 / 線 / 面 / 體卡片，使該宣稱升為 L1 直引；
2. **降級 L2 並寫推導**：保留宣稱，但於文中明標 "derived from [[A]] + [[B]]"，讓讀者知道這是合理外推而非引用；
3. **砍掉**：直接刪除該宣稱，重寫該段避開未錨點。
