# Step 1 — Use Case 升級規格（MegaProject 商業營運整合）

> **觸發規則**：SKILL.md §1e — Story 之 INVEST 評分 S ≤ 2 或 E ≤ 2 即須升級為 Use Case。
> **本檔涵蓋**：6 / 6 stories 全數升級（皆 S/E 雙觸發）。
> **語言契約**：本檔遵守 Rule 6，所有面向使用者之輸出皆為繁體中文。

---

## Use Case UC-1：統一營運 Dashboard

> **觸發原因**：Story 1 的 INVEST 評分 S=1 / E=2，雙超過閾值（≤2）。
> **對應 User Story**：見 `step1_user_stories.md` §Story 1.

### 範圍（Scope）
**IN**：跨 5 子系統 canonical store 之 KPI 查詢、月度報表 PDF 匯出、降級顯示、首屏 P95 < 2s（行動端 + Web）、SSO 登入 [[B_megaproject]]。
**OUT**：5 子系統 connector 之同步邏輯（屬 UC-2 ~ UC-5）、異常偵測（UC-6）、季度 audit 報表生成（UC-5）。

### 主要使用者（Primary Actor）
[[P_global_admin]] 全球營運主管

### 利害關係人 / 利益（Stakeholders & Interests）
- [[P_global_admin]]：將月度報表時間從 40h 降至 < 2h
- 區域副主管（衍生 actor，待 Step 3 DDD 確認）：唯讀檢視本區資料
- 內部 audit team：可由 dashboard 跳轉至 evidence

### 前置條件（Preconditions）
- 5 個子系統 connector（UC-2 ~ UC-5）皆至少完成 ingest 至 canonical store 之 v1
- SSO（OIDC）已配置；[[P_global_admin]] 帳號已 provision
- 跨國貨幣與時區同步表已就緒（橫切元件，內含於本 UC）

### 觸發條件（Trigger）
[[P_global_admin]] 登入 dashboard，或月度排程於首工作日 09:00 觸發報表自動產出

### 主要流程（Main Success Flow）
1. [[P_global_admin]] 經 SSO 登入 dashboard
2. 系統檢查 5 子系統前夜同步 `_sync_log` 狀態
3. 系統渲染 5 子系統 KPI 卡片（含最後同步時戳）、貨幣以使用者偏好幣別呈現、時戳轉指定 IANA 時區
4. [[P_global_admin]] 點選「匯出 PDF / Excel」
5. 系統產出月度報表檔
6. **後置狀態**：報表存檔於 reports store、操作寫入 audit log

### 替代流程（Alternative Flows）
- **AF-1（行動端開啟）**：步驟 3 改為 RWD 佈局，KPI 卡片切換為直式列表
- **AF-2（細粒度 RBAC）**：步驟 3 前先依 RBAC 規則過濾使用者可見之子系統 / 國別

### 例外流程（Exception Flows）
- **EF-1 — 某子系統前夜同步失敗**：
  - 偵測時機：步驟 2 `_sync_log` 偵測到 `status=partial`
  - 處理：該子系統卡片顯示 `partial_data=true` 標籤、最後成功同步時戳、與「補抓」按鈕
  - 對 Actor 的可見影響：失敗子系統明示降級，其餘 4 子系統正常顯示
- **EF-2 — canonical store 查詢超時**：
  - 偵測時機：步驟 3 KPI 查詢 > 10s
  - 處理：以前一日快照填充並標示 `stale=true`
  - 對 Actor 的可見影響：使用者看到資料但帶有時效警示
- **EF-3 — SSO IdP 不可用**：
  - 偵測時機：步驟 1 OIDC redirect 失敗
  - 處理：fallback 至本地帳號（僅 break-glass admin）；推播至運維 channel
  - 對 Actor 的可見影響：[[P_global_admin]] 無法登入，須運維介入

### 成功後置條件（Postconditions on Success）
- canonical store 查詢紀錄、報表匯出、登入事件寫入 audit log
- 月度報表檔（PDF/Excel）持久化至 reports store
- 系統狀態：[[P_global_admin]] 之 session 仍有效

### 失敗後置條件（Postconditions on Failure）
- 部分結果保留（已渲染之子系統卡片可截圖留存）
- audit log 仍記錄失敗事件
- 何時可重試：connector 補抓完成後即可重新整理
- 人工介入閾值：SSO IdP 失效超過 1 小時須運維介入

### 開放問題 / 已知未知（Open Questions / Known Unknowns）
- 月度報表 PDF 之版式（單頁總覽 / 多頁明細）尚未敲定 → 需與 [[P_global_admin]] 確認樣板
- 行動端是否需 native app 或 PWA 即可 → 待產品決策
- 細粒度 RBAC 之軸（子系統 × 國別 × 動作）會放大 UI 複雜度 → 須 Step 3 DDD 確認軸數

### 預估拆解（Estimated Decomposition）
> 因 S=1，列出本 UC 應拆出之子 Story（供 Step 6 `implement-agile` 排程使用）。
- Story 1.1 — KPI 卡片 + 月度報表骨架（Web 端，僅 1 子系統 stub）（S ≈ 4）
- Story 1.2 — 5 子系統 KPI 整合與降級顯示（S ≈ 3，待 UC-2 ~ UC-5 任 1 ready 後啟動）
- Story 1.3 — SSO（OIDC）登入 + audit log（S ≈ 4）
- Story 1.4 — 細粒度 RBAC（子系統 × 國別 × 動作）（S ≈ 3）
- Story 1.5 — 跨國貨幣與時區轉換層（S ≈ 4）
- Story 1.6 — 行動端 RWD / PWA（S ≈ 3）
- Story 1.7 — PDF / Excel 匯出（S ≈ 4）

---

## Use Case UC-2：訂閱子系統整合 connector

> **觸發原因**：Story 2 的 INVEST 評分 S=1 / E=2，雙超過閾值（≤2）。
> **對應 User Story**：見 `step1_user_stories.md` §Story 2.

### 範圍（Scope）
**IN**：4 套外部支付閘道（如 Stripe / Adyen / Braintree / PayPal — 具體 4 套於 Step 2 確認）+ SAP CRM 訂閱客戶主檔，正規化至 canonical 訂閱 schema [[P_subscription_pipeline]]。
**OUT**：訂閱業務規則（自動續訂、退款）、dashboard 顯示（UC-1）、跨閘道對帳之合規檢核（UC-5）。

### 主要使用者（Primary Actor）
[[P_global_admin]]（消費者）；connector 由排程觸發，非互動式

### 利害關係人 / 利益（Stakeholders & Interests）
- [[P_global_admin]]：訂閱層即時資料以入月度報表
- 財務團隊（衍生 actor）：對帳所需明細
- SAP partner：合約合規之資料拉取頻率

### 前置條件（Preconditions）
- 4 套閘道 API 憑證已於 secret store 配置
- SAP CRM partner adapter 認證通過、partner 合約已生效
- canonical 訂閱 schema v1 已 freeze

### 觸發條件（Trigger）
排程於 UTC 23:00 觸發；可由運維手動補抓

### 主要流程（Main Success Flow）
1. 排程觸發 connector
2. Connector 並行拉取 4 閘道 + SAP CRM 之當日 delta（rate-limit per source）
3. 各來源原始紀錄寫入 staging store
4. 經 schema 轉換、SAP customer 主檔對應、貨幣 canonical 化
5. 寫入 canonical 訂閱表；統計同步指標
6. **後置狀態**：`_sync_log` 寫入 `status=success`；ingest 完成率 ≥ 99%、單筆延遲 < 30 分鐘

### 替代流程（Alternative Flows）
- **AF-1（SAP customer 未對應）**：步驟 4 若 customer_id 對不上，標 `unmapped`、進 reconciliation queue；不阻斷其餘紀錄
- **AF-2（手動補抓）**：運維可指定日期區間 + 來源子集重跑 connector，覆寫 staging 而非 canonical

### 例外流程（Exception Flows）
- **EF-1 — 閘道 API 5xx / timeout**：
  - 偵測時機：步驟 2 任一來源
  - 處理：exponential backoff 重試 3 次；仍失敗則 `_sync_log` 寫入 `status=partial`
  - 對 Actor 的可見影響：dashboard 顯示部分降級；告警推播
- **EF-2 — SAP partner 合約速率超限**：
  - 偵測時機：步驟 2 收到 429
  - 處理：自動降速；若整體窗口將超 30 分鐘 → 切換為「次日補抓」並標 `deferred`
  - 對 Actor 的可見影響：當日訂閱 KPI 延後一日呈現
- **EF-3 — schema 對應失敗（閘道改版）**：
  - 偵測時機：步驟 4 transform layer 拒絕未知欄位
  - 處理：將該批寫入 quarantine；告警 dev team；保持其餘來源繼續
  - 對 Actor 的可見影響：明示某來源 stale

### 成功後置條件（Postconditions on Success）
- canonical 訂閱表新增當日 delta
- `_sync_log` 寫入 `status=success` + 指標
- 各來源 raw snapshot 保留 90 天（供對帳）

### 失敗後置條件（Postconditions on Failure）
- 已成功來源之資料保留
- 失敗來源於下次排程自動補抓；亦可手動觸發
- 人工介入閾值：同一來源連續失敗 3 次 → on-call 介入

### 開放問題 / 已知未知（Open Questions / Known Unknowns）
- SAP partner 合約允許之拉取頻率與資料粒度（須與 SAP partner 簽 NDA 後確認）
- 4 套閘道之 webhook vs pull 選擇（webhook 較即時但 SAP 須 pull）
- 貨幣 canonical 化之 base currency（待 UC-1 之跨國貨幣同步層敲定）

### 預估拆解（Estimated Decomposition）
- Story 2.1 — 1 個閘道 connector + canonical schema v1（POC，S ≈ 4）
- Story 2.2 — 擴展至 4 套閘道（S ≈ 3，重複套用 v1 模式）
- Story 2.3 — SAP CRM partner adapter（S ≈ 3，含合約流程）
- Story 2.4 — `_sync_log` + 降級告警機制（S ≈ 4）
- Story 2.5 — 對帳 reconciliation queue（S ≈ 3）

---

## Use Case UC-3：庫存子系統整合（含 1998 WMS Legacy）

> **觸發原因**：Story 3 的 INVEST 評分 S=1 / E=1，雙超過閾值（≤2）；**E=1 為本批最高風險**。
> **對應 User Story**：見 `step1_user_stories.md` §Story 3.

### 範圍（Scope）
**IN**：8 倉庫 × 3 WMS（2 套現代 REST + 1 套 1998 legacy COBOL）之 SKU 數量、入出庫事件，正規化至 canonical inventory schema [[P_inventory_pipeline]]。
**OUT**：庫存業務決策（補貨建議）、WMS 內部變更（不寫入 legacy）、dashboard 顯示（UC-1）。

### 主要使用者（Primary Actor）
[[P_global_admin]]；connector 排程觸發

### 利害關係人 / 利益（Stakeholders & Interests）
- [[P_global_admin]]：全球庫存水位視圖
- 倉儲營運：legacy WMS 不能因整合而中斷既有作業
- 運維：COBOL bridge 之穩定性

### 前置條件（Preconditions）
- 2 套現代 WMS 之 REST API 憑證已配置
- 1998 legacy WMS：COBOL bridge 程序已部署於 production-like 鏡像、EBCDIC ↔ UTF-8 對照表已校準
- canonical inventory schema v1 已 freeze

### 觸發條件（Trigger）
排程於 UTC 22:00 觸發；legacy 之 batch window 由 WMS 端推播

### 主要流程（Main Success Flow）
1. 排程觸發庫存 connector
2. 並行拉取 2 套 REST WMS 之當日 delta（含 8 倉庫之 SKU 變動）
3. 等待 1998 legacy WMS 之 batch window，由 COBOL bridge 將 flat-file 轉成 canonical event
4. 統一 SKU master 對應（跨 WMS 之 SKU code 不一致須查 mapping）
5. 寫入 canonical 庫存表；計算對齊率
6. **後置狀態**：cross-WMS SKU 對齊率 ≥ 99.5%、同步窗 ≤ 60 分鐘

### 替代流程（Alternative Flows）
- **AF-1（SKU mapping 缺失）**：步驟 4 若 mapping 不存在，標 `sku_unmapped`、進 reconciliation；不阻斷其餘
- **AF-2（legacy batch 延遲）**：步驟 3 若 batch window 晚於排程，connector 延後等待至 60 分鐘上限

### 例外流程（Exception Flows）
- **EF-1 — COBOL bridge 崩潰**：
  - 偵測時機：步驟 3 程序狀態 / 心跳遺失
  - 處理：標 `legacy_stale`、保留前一日 snapshot；推播運維 channel
  - 對 Actor 的可見影響：dashboard 顯示該 WMS 降級
- **EF-2 — EBCDIC 解碼錯誤**：
  - 偵測時機：步驟 3 轉碼層拒絕 byte sequence
  - 處理：將該批寫入 quarantine；retain raw file；告警 dev team
  - 對 Actor 的可見影響：legacy WMS 部分庫存 stale
- **EF-3 — 對齊率 < 99.5%**：
  - 偵測時機：步驟 5 統計階段
  - 處理：寫 `_sync_log status=degraded`；不阻斷 ingest 但觸發告警
  - 對 Actor 的可見影響：dashboard 顯示資料品質警示

### 成功後置條件（Postconditions on Success）
- canonical 庫存表反映 8 倉庫全部 SKU 最新 quantity
- `_sync_log` 寫入指標
- legacy WMS 之 raw flat-file 保留 90 天

### 失敗後置條件（Postconditions on Failure）
- 已成功 WMS 之資料保留
- legacy 失敗則前一日 snapshot 維持；重試窗 = 下個 batch window
- 人工介入閾值：COBOL bridge 連續 2 次失敗 → 啟動 disaster runbook

### 開放問題 / 已知未知（Open Questions / Known Unknowns）⚠️ E=1 重災區
- COBOL bridge 之**現成框架稀少**（Step 0 §3 風險 a）→ 需評估 IBM 之 Host Integration / 自製 / 第三方
- 1998 legacy WMS 是否有 staging 鏡像可供開發 → 若無，須先建鏡像（額外 sprint）
- EBCDIC code page（IBM-37 / IBM-1047 / 其他）需與該倉儲 IT 確認
- SKU master 是否有跨 WMS 之 single source of truth → 若無須先建 mapping 表
- 8 倉庫之 timezone 差異對 batch window 之影響

### 預估拆解（Estimated Decomposition）
- Story 3.1 — 1 套現代 WMS connector（POC，S ≈ 4）
- Story 3.2 — 擴展至 2 套現代 WMS + 8 倉庫聚合（S ≈ 3）
- Story 3.3 — **COBOL bridge POC**（S ≈ 2，可能再拆；需先評估框架）
- Story 3.4 — COBOL bridge production 化 + EBCDIC 解碼穩定性（S ≈ 2，可能再拆）
- Story 3.5 — SKU master mapping 表 + reconciliation queue（S ≈ 4）
- Story 3.6 — 對齊率監控 + 降級告警（S ≈ 4）

---

## Use Case UC-4：薪資子系統整合（7 國稅制 + GDPR/SOC2）

> **觸發原因**：Story 4 的 INVEST 評分 S=1 / E=2，雙超過閾值（≤2）。
> **對應 User Story**：見 `step1_user_stories.md` §Story 4.

### 範圍（Scope）
**IN**：7 國（具體國別於 Step 2 確認）之薪資結算、稅務計算（可組態 rule engine）、GDPR data minimization、SOC2 audit log [[P_payroll_pipeline]]。
**OUT**：實際薪資撥款流程、人事資料維護（HRIS）、dashboard 顯示（UC-1）、季度合規 audit 報告（UC-5）。

### 主要使用者（Primary Actor）
[[P_global_admin]]；rule engine 更新由合規團隊發起

### 利害關係人 / 利益（Stakeholders & Interests）
- [[P_global_admin]]：跨國薪資成本可視
- 合規團隊：rule engine 之版本控制
- 員工：GDPR 下之資料最小化權利

### 前置條件（Preconditions）
- 7 國稅制規則已於 rule engine 配置且通過版本驗證
- canonical 薪資 schema v1 已 freeze
- GDPR PII 欄位清單已分類（敏感度標籤）
- SOC2 audit log 之 immutable 儲存（如 append-only event store）已就緒

### 觸發條件（Trigger）
月底排程觸發；合規團隊發起 rule engine 版本更新

### 主要流程（Main Success Flow）
1. 月底排程觸發 7 國薪資結算
2. 各國 rule engine 載入當前版本規則
3. 計算薪資與稅務；產生員工層級結算紀錄
4. PII 欄位於寫入時加密；audit log 記錄每筆變更（actor / timestamp / before-after）
5. 寫入 canonical 薪資表
6. **後置狀態**：7 國全部結算紀錄入庫；audit log 涵蓋率 100%

### 替代流程（Alternative Flows）
- **AF-1（rule engine 中期更新）**：合規團隊更新某國規則版本 → 系統下次結算自動套用新版；保留 history；提供「以舊規則重跑」按鈕
- **AF-2（員工 GDPR 請求）**：員工請求資料導出 / 刪除 → 系統依 GDPR 流程處理；audit log 記錄請求

### 例外流程（Exception Flows）
- **EF-1 — rule engine 規則衝突**：
  - 偵測時機：步驟 2 載入規則時偵測到版本衝突
  - 處理：拒絕該國結算；告警合規團隊；其餘 6 國繼續
  - 對 Actor 的可見影響：dashboard 顯示該國 `payroll_blocked`
- **EF-2 — PII 加密失敗**：
  - 偵測時機：步驟 4
  - 處理：完全 rollback 該國當批；告警 dev team；不可繼續以明文寫入
  - 對 Actor 的可見影響：該國 stale
- **EF-3 — SOC2 audit log 寫入失敗**：
  - 偵測時機：步驟 4
  - 處理：rollback；retry 至 immutable store；若仍失敗則暫停薪資寫入
  - 對 Actor 的可見影響：薪資結算整體暫停（合規優先於可用性）

### 成功後置條件（Postconditions on Success）
- canonical 薪資表更新
- audit log 涵蓋 100% 變更
- PII 欄位於儲存層皆已加密
- rule engine 之該版本 hash 寫入結算紀錄（供日後重跑）

### 失敗後置條件（Postconditions on Failure）
- 失敗國別之資料保留前期狀態
- 重試窗 = 下個結算日；亦可手動觸發
- 人工介入閾值：rule engine 衝突 / audit log 寫入失敗 → 立即人工

### 開放問題 / 已知未知（Open Questions / Known Unknowns）
- 7 國具體為哪 7 國（Step 0 未明說）→ 需 Step 2 確認；不同國別之 rule engine 複雜度差異大
- rule engine 之 DSL 選擇（自寫 / Drools / OPA / 表單式）
- GDPR data subject right 之處理流程（導出 / 刪除）是否屬本 UC 範圍
- 跨年度規則之歷史重算（年度稅制異動，Step 0 §3 風險 b）

### 預估拆解（Estimated Decomposition）
- Story 4.1 — canonical 薪資 schema + 1 國 rule engine POC（S ≈ 3）
- Story 4.2 — 擴展至 7 國 rule engine（每國 1 sprint，計 ~3-4 sprint）（S ≈ 2 per 國）
- Story 4.3 — PII 加密 + GDPR data minimization 層（S ≈ 3）
- Story 4.4 — SOC2 immutable audit log（S ≈ 4）
- Story 4.5 — rule engine 版本控制 + 重跑能力（S ≈ 3）

---

## Use Case UC-5：合規子系統整合（4 套標準、季度 audit）

> **觸發原因**：Story 5 的 INVEST 評分 S=1 / E=2，雙超過閾值（≤2）。
> **對應 User Story**：見 `step1_user_stories.md` §Story 5.

### 範圍（Scope）
**IN**：4 套合規標準（GDPR、SOC2、其餘 2 套於 Step 2 確認）之控制項定義、跨 5 子系統 evidence 自動收集、季度 audit 報告自動產出 [[P_compliance_pipeline]]。
**OUT**：人工 audit 訪談、合規培訓、dashboard 顯示（UC-1）。

### 主要使用者（Primary Actor）
[[P_global_admin]]；audit team 為次要 actor

### 利害關係人 / 利益（Stakeholders & Interests）
- [[P_global_admin]]：取代季度人工拼湊 evidence
- 內部 audit team：自動化 evidence trail
- 外部 auditor：可重現之報告

### 前置條件（Preconditions）
- 4 套合規標準之控制項對應已建立（control ↔ evidence source）
- 5 子系統 canonical store 皆已上線且具完整 event log
- 季度結算日已於系統設定

### 觸發條件（Trigger）
排程於季度結算日觸發；運維可手動重跑

### 主要流程（Main Success Flow）
1. 排程於季度結算日觸發
2. 系統依 4 套標準逐套執行控制項檢核
3. 每控制項自動從相對應之 canonical event log 收集 evidence
4. 將 evidence 連結回原始 event（trail）
5. 渲染 4 份 audit 報告 PDF（每標準 1 份）
6. **後置狀態**：4 份報告產出；產出時間 < 30 分鐘；evidence trail 可雙向追溯

### 替代流程（Alternative Flows）
- **AF-1（手動重跑）**：audit team 指定特定標準 / 季度重跑；不覆寫先前報告，產生新版本
- **AF-2（控制項臨時更新）**：合規團隊更新控制項 → 下次 audit 套用；舊版報告保留

### 例外流程（Exception Flows）
- **EF-1 — Evidence source 不可用**：
  - 偵測時機：步驟 3 某子系統 canonical store 無對應 event
  - 處理：該控制項標 `evidence_missing`、報告於該節高亮；不阻斷其餘控制項
  - 對 Actor 的可見影響：報告局部空白；觸發告警
- **EF-2 — 違規事件命中**：
  - 偵測時機：步驟 2 規則檢核階段
  - 處理：報告於該節以 `severity=high` 標示；同步觸發即時告警 channel；dashboard 合規分頁高亮
  - 對 Actor 的可見影響：違規顯著呈現於報告與 dashboard
- **EF-3 — PDF 渲染失敗**：
  - 偵測時機：步驟 5
  - 處理：retry；若仍失敗則保留中介資料、產出 HTML 版作為 fallback
  - 對 Actor 的可見影響：報告格式降級但內容可讀

### 成功後置條件（Postconditions on Success）
- 4 份 audit 報告 PDF 持久化於 reports store
- evidence trail 索引建立（雙向）
- 報告 hash 寫入 immutable audit log（供外部 auditor 驗證）

### 失敗後置條件（Postconditions on Failure）
- 已完成之控制項結果保留
- 失敗控制項於下次排程重試；亦可手動觸發
- 人工介入閾值：同一控制項連續 2 季失敗 → 合規團隊介入

### 開放問題 / 已知未知（Open Questions / Known Unknowns）
- 「4 套合規標準」具體為哪 4 套（Step 0 僅明示 GDPR / SOC2）→ Step 2 確認
- 各控制項 ↔ event source 之對應表由誰維護（合規團隊 vs dev team）
- 跨子系統 evidence 之時間對齊（季度切點之 UTC vs 各地當地時區）
- 外部 auditor 之 PDF 驗章方式（PAdES / DSS / 客製）

### 預估拆解（Estimated Decomposition）
- Story 5.1 — 控制項 ↔ evidence source 對應 schema（S ≈ 4）
- Story 5.2 — 1 套標準（GDPR）之 evidence collector + 報告渲染（POC，S ≈ 3）
- Story 5.3 — 擴展至 4 套標準（S ≈ 3 per 標準）
- Story 5.4 — Evidence trail 雙向索引（S ≈ 3）
- Story 5.5 — 違規事件即時告警串接（與 UC-6 共用 channel）（S ≈ 4）
- Story 5.6 — PDF 驗章 + immutable hash log（S ≈ 4）

---

## Use Case UC-6：跨子系統異常偵測 + 即時告警引擎

> **觸發原因**：Story 6 的 INVEST 評分 S=2 / E=2，雙超過閾值（≤2）。
> **對應 User Story**：見 `step1_user_stories.md` §Story 6.

### 範圍（Scope）
**IN**：跨子系統規則 DSL、規則執行引擎、alert 寫入與分發（Slack / email / 行動 push）、heartbeat 監控、fallback 至 threshold-only 規則 [[B_megaproject]]。
**OUT**：單一子系統內之 anomaly（屬該子系統 connector 之自我監控）、長時間 ML-based 偵測（v2+ 議題）。

### 主要使用者（Primary Actor）
[[P_global_admin]]（告警接收者）；領域專家（規則作者）為次要 actor

### 利害關係人 / 利益（Stakeholders & Interests）
- [[P_global_admin]]：即時介入而非事後檢視
- 領域專家：以 DSL 表達 cross-domain 規則
- 運維：告警系統本身之可用性

### 前置條件（Preconditions）
- ≥2 子系統 canonical store 已上線（UC-2 ~ UC-5 任 2 ready）
- 規則 DSL v1 已敲定且至少 5-10 條跨域規則初版已撰寫
- 告警 channel（Slack workspace / email service / push provider）皆已配置

### 觸發條件（Trigger）
排程每 15 分鐘輪詢評估；亦可由 event-driven webhook 觸發即時規則

### 主要流程（Main Success Flow）
1. 偵測引擎於排程或事件觸發
2. 引擎逐條評估 cross-domain 規則
3. 若觸發任一規則 → 寫入 alert 表、依 severity 路由至對應 channel
4. 告警分發（Slack / email / 行動 push）；同 root cause 5 分鐘窗內 > 10 次自動合併為單一 incident
5. **後置狀態**：alert 寫入 alert store；端到端延遲 ≤ 5 分鐘

### 替代流程（Alternative Flows）
- **AF-1（規則 onboarding）**：領域專家以 DSL 撰寫新規則 → 進入 staging 評估 ≥ 24h → 通過後 promote 至 production
- **AF-2（規則靜音）**：[[P_global_admin]] 可暫時 mute 某規則（例：已知維護窗）；mute 寫入 audit log

### 例外流程（Exception Flows）
- **EF-1 — 偵測引擎 crash**：
  - 偵測時機：監控系統 30 分鐘內未收 heartbeat
  - 處理：觸發 meta-alert（「告警系統本身停擺」）；自動切換 fallback 至 threshold-only 規則維持基線偵測
  - 對 Actor 的可見影響：[[P_global_admin]] 收到 meta-alert；非完全失效
- **EF-2 — 告警風暴**：
  - 偵測時機：5 分鐘窗 alert 量 > 100
  - 處理：啟動 throttling；保留全部於 store 但限制 push 頻率；推播「進入風暴模式」單一告警
  - 對 Actor 的可見影響：避免訊息轟炸但保留可追溯性
- **EF-3 — 規則誤觸（false positive）**：
  - 偵測時機：使用者標記 alert 為 false positive
  - 處理：寫入 feedback；該規則之 confidence 降權；連續 3 次後自動進入 review queue
  - 對 Actor 的可見影響：減少噪音

### 成功後置條件（Postconditions on Success）
- alert 寫入 alert store
- 推播完成（含 ack 狀態）
- 規則執行統計寫入 metrics store

### 失敗後置條件（Postconditions on Failure）
- alert 保留（即便推播失敗）
- 推播失敗於下次 retry window 重試
- 人工介入閾值：偵測引擎 fallback 持續 > 1 小時

### 開放問題 / 已知未知（Open Questions / Known Unknowns）
- Cross-domain 規則 DSL 之表達力（簡單 threshold vs Datalog-style）
- 領域專家是否能直接寫 DSL，或需 UI 包裝
- 告警 channel 之 ack / escalation 流程（PagerDuty / Opsgenie / 自建）
- 規則 backtesting 機制（歷史資料重放）

### 預估拆解（Estimated Decomposition）
- Story 6.1 — Alert store + 基本 threshold 規則執行（S ≈ 4）
- Story 6.2 — Cross-domain DSL + 規則執行引擎（S ≈ 3）
- Story 6.3 — 告警分發（Slack / email / push）+ 合併去重（S ≈ 4）
- Story 6.4 — Heartbeat 監控 + meta-alert + fallback（S ≈ 3）
- Story 6.5 — 規則 onboarding workflow（staging → promote）（S ≈ 3）
- Story 6.6 — 規則 backtesting + false-positive feedback loop（S ≈ 3）

---

## 升級彙整

| UC | 對應 Story | 觸發分數 | 拆解後預估子 story 數 | 風險等級 |
|---|---|---|---|---|
| UC-1 統一 dashboard | Story 1 | S=1, E=2 | 7 | 中 |
| UC-2 訂閱 connector | Story 2 | S=1, E=2 | 5 | 中（SAP partner） |
| UC-3 庫存 + COBOL | Story 3 | S=1, E=1 | 6 | **高（COBOL bridge）** |
| UC-4 薪資 + 稅制 | Story 4 | S=1, E=2 | 5 | 中（7 國別異動） |
| UC-5 合規 audit | Story 5 | S=1, E=2 | 6 | 中（控制項定義） |
| UC-6 異常偵測 | Story 6 | S=2, E=2 | 6 | 中（DSL 設計） |

合計拆解後子 story ≈ 35，與 Step 0 Agile Seed 估計之 ~40 sprint 大致對齊（derived from [[B_megaproject]] §三）。Step 6 `implement-agile` 應據此細化排程。
