# Step 1 — User Stories（使用者故事）+ BDD + INVEST

> **來源**：`step0_three_dim_decomposition.md` §一、功能需求維度
> **Knowledge 錨點**：`step0_knowledge_anchors.md`（6 張卡）
> **語言契約**：本檔遵守 Rule 6，所有面向使用者之輸出皆為繁體中文。

## 候選功能盤點

從 Step 0 功能需求段中萃取下列 6 條候選功能（均為 [[B_megaproject]] 必須之核心能力）。Step 0 功能段另列「跨國貨幣與時區同步、SSO、細粒度 RBAC、行動端、API、報表匯出」等橫切需求，併入主流程 story 之 Gherkin 與 Use Case 範圍，不再各自開 story，避免落入 "writing too many tiny stories" 反模式（SKILL.md §1b 上限 10）。

1. **Story 1**：統一營運 dashboard（核心價值載體；[[P_global_admin]] 月度 40h → <2h）
2. **Story 2**：訂閱子系統整合 connector（[[P_subscription_pipeline]]：4 套外部閘道 + SAP CRM）
3. **Story 3**：庫存子系統整合 connector（[[P_inventory_pipeline]]：8 倉庫 + 3 WMS，含 1998 legacy COBOL）
4. **Story 4**：薪資子系統整合 connector（[[P_payroll_pipeline]]：7 國稅制 + GDPR/SOC2）
5. **Story 5**：合規子系統整合 connector（[[P_compliance_pipeline]]：4 套標準、季度 audit）
6. **Story 6**：跨子系統異常偵測 + 即時告警引擎（橫切於 4 子系統之上）

---

## Story 1：統一營運 Dashboard（月度報表整合）

**身為**（As a）[[P_global_admin]] 全球營運主管，
**我想要**（I want to）在單一 dashboard 取得跨 5 子系統之月度營運報表，
**以便於**（so that）將月度報表產出時間從 40 小時降至 < 2 小時 [[B_megaproject]]。

#### 驗收條件（Acceptance Criteria）

**Scenario 1**：本月報表於每月首工作日 09:00 前自動產出
- **Given**（假設）5 子系統 connector 皆於前一日 23:59 完成資料同步
- **When**（當）當月首工作日 09:00 [[P_global_admin]] 開啟 dashboard
- **Then**（則）「月度報表」分頁顯示 5 子系統全部 KPI；報表生成時戳 ≤ 09:00；[[P_global_admin]] 自操作至匯出 PDF 總耗時 < 2 小時

**Scenario 2**：任一子系統前夜同步失敗時，dashboard 須明示降級
- **Given**（假設）4 個 connector 同步成功、1 個（例：[[P_inventory_pipeline]]）失敗
- **When**（當）[[P_global_admin]] 開啟 dashboard
- **Then**（則）失敗之子系統區塊顯示 `partial_data=true` 標籤、最後成功同步時戳、與「補抓」按鈕；其餘 4 子系統正常顯示

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 1 | dashboard 是 5 子系統整合之**末端**，需 Story 2-6 全部上線後才有實質資料；無法以 mock 兌現實際價值（derived from [[B_megaproject]] critical path） |
| N (Negotiable)  | 4 | 描述意圖（單一檢視）；前端框架、報表引擎皆未綁定 |
| V (Valuable)    | 5 | 量化價值已錨定（40h → <2h），直接引用 [[B_megaproject]] |
| E (Estimable)   | 2 | 整合 5 個尚未穩定之 upstream，估時誤差遠超 2x（derived from [[B_megaproject]] + 5 P 卡未知） |
| S (Small)       | 1 | 此 story 之達成 ≡ 整個 18-24 個月專案完成；多季度等級（derived from [[B_megaproject]] timeline） |
| T (Testable)    | 3 | Gherkin 可寫，但需 5 子系統整合測試環境，非單元可驗 |

→ **S=1 且 E=2，雙重觸發 Use Case 升級 → 見 `step1_use_cases.md` §UC-1**

---

## Story 2：訂閱子系統整合 connector

**身為**（As a）[[P_global_admin]] 全球營運主管，
**我想要**（I want to）讓系統自動匯總 4 套外部支付閘道 + SAP CRM 之訂閱狀態至 canonical store，
**以便於**（so that）取代既有手動拉檔流程、為月度報表提供訂閱層即時資料 [[P_subscription_pipeline]] [[B_megaproject]]。

#### 驗收條件（Acceptance Criteria）

**Scenario 1**：每日 23:00 自動拉取 4 閘道訂閱明細並寫入 canonical store
- **Given**（假設）4 套閘道 API 憑證已配置、SAP CRM partner adapter 已認證
- **When**（當）排程於 23:00 觸發 connector
- **Then**（則）canonical 訂閱表新增當日 delta 紀錄；4 閘道 + SAP 共 5 來源之 ingest 完成率 ≥ 99%、單筆延遲 < 30 分鐘

**Scenario 2**：閘道 API 超時或斷線
- **Given**（假設）任一閘道於 connector 拉取階段回傳 5xx 或 timeout
- **When**（當）connector 偵測到失敗
- **Then**（則）對該來源以 exponential backoff 重試 3 次；最終仍失敗則於 `_sync_log` 寫入 `status=partial`，並推播至 [[P_global_admin]] 之告警 channel

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 3 | Connector 本身可獨立開發/部署；其價值需待 Story 1 dashboard 才完整呈現 |
| N (Negotiable)  | 4 | 描述意圖；ETL 框架（Airflow / Dagster / 自寫）皆開放 |
| V (Valuable)    | 3 | 已錨定 [[P_subscription_pipeline]]；單看此 story 無法立即兌現 40h → 2h，須與其他 connector 合流 |
| E (Estimable)   | 2 | 4 外部閘道 + 1 SAP partner 合約各有未知；SAP 整合受 partner 流程影響，誤差大（derived from [[P_subscription_pipeline]]） |
| S (Small)       | 1 | 5 個 upstream 整合無法於 1 sprint 完成；屬於 multi-sprint epic |
| T (Testable)    | 4 | 可以各 sandbox + contract test 驗證；Gherkin 涵蓋成功與降級兩路徑 |

→ **S=1 且 E=2，雙重觸發 Use Case 升級 → 見 `step1_use_cases.md` §UC-2**

---

## Story 3：庫存子系統整合（含 1998 WMS Legacy）

**身為**（As a）[[P_global_admin]] 全球營運主管，
**我想要**（I want to）讓系統匯總 8 倉庫 / 3 WMS（含 1998 legacy）之庫存狀態至 canonical inventory store，
**以便於**（so that）月度報表能即時反映跨倉庫存水位 [[P_inventory_pipeline]] [[B_megaproject]]。

#### 驗收條件（Acceptance Criteria）

**Scenario 1**：每日從 3 WMS 同步至 canonical inventory store
- **Given**（假設）3 WMS 皆建立連線：2 套以 REST、1 套（1998 legacy）經 COBOL bridge
- **When**（當）排程於 22:00 觸發庫存 connector
- **Then**（則）canonical 庫存表反映 8 倉庫全部 SKU 之最新 quantity；同步窗 ≤ 60 分鐘；cross-WMS SKU 對齊率 ≥ 99.5%

**Scenario 2**：1998 COBOL bridge 不穩定
- **Given**（假設）COBOL bridge 於同步中崩潰或回傳 EBCDIC 解碼錯誤
- **When**（當）connector 偵測到 bridge 失敗
- **Then**（則）將該 WMS 標記為 `legacy_stale`、保留前一日 snapshot 作為 fallback；推播至運維 channel；該批 sync `status=degraded`

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 3 | 可獨立開發；與其他子系統解耦 |
| N (Negotiable)  | 3 | 描述意圖；但 COBOL bridge 現成方案稀少（Step 0 §3 風險 a），實質接近指定路徑 |
| V (Valuable)    | 3 | 已錨定 [[P_inventory_pipeline]]；單看 story 仍需匯入 dashboard 才有 [[P_global_admin]] 端價值 |
| E (Estimable)   | 1 | 1998 COBOL bridge **少有現成框架**（Step 0 §3 風險 a 明示），未知未知主導；估時誤差遠 > 2x |
| S (Small)       | 1 | 8 倉庫 + 3 WMS + legacy COBOL 不可能 1 sprint 完成；多 sprint epic |
| T (Testable)    | 2 | 1998 legacy 缺正式 sandbox；測試需 production-like 鏡像才能驗 |

→ **S=1 且 E=1，雙重觸發 Use Case 升級 → 見 `step1_use_cases.md` §UC-3（風險最高）**

---

## Story 4：薪資子系統整合（7 國稅制 + GDPR/SOC2）

**身為**（As a）[[P_global_admin]] 全球營運主管，
**我想要**（I want to）讓系統匯總 7 國之薪資與稅務報表，並符合 GDPR/SOC2 之資料處理規範，
**以便於**（so that）月度報表能呈現跨國薪資成本與合規狀態 [[P_payroll_pipeline]] [[B_megaproject]]。

#### 驗收條件（Acceptance Criteria）

**Scenario 1**：月底跑 7 國薪資並產出符合 SOC2 的 audit log
- **Given**（假設）7 國稅制規則皆已於 rule engine 設定且通過版本驗證
- **When**（當）月底執行薪資結算
- **Then**（則）7 國薪資結算紀錄全部寫入 canonical store；audit log 涵蓋每筆變更之 actor / timestamp / before-after；GDPR PII 欄位於 dashboard 視圖經 minimization 處理（遮罩或聚合層）

**Scenario 2**：某國稅制中期變動
- **Given**（假設）某國（如：德國）於月中發佈新稅率
- **When**（當）合規團隊更新 rule engine 之該國規則版本
- **Then**（則）系統於下一次結算自動套用新版規則；舊版規則保留 history；提供「以舊規則重跑」按鈕以利對比

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 3 | 可獨立開發；rule engine 與其他子系統解耦 |
| N (Negotiable)  | 4 | 描述意圖；rule engine 框架未綁 |
| V (Valuable)    | 3 | 錨定 [[P_payroll_pipeline]]；單看 story 仍需匯入 dashboard 才完整 |
| E (Estimable)   | 2 | 7 國稅制每年皆異動（Step 0 §3 風險 b），rule engine 形狀需求未定；估時誤差 > 2x |
| S (Small)       | 1 | 7 國 + GDPR/SOC2 合規層不可能 1 sprint 完成 |
| T (Testable)    | 3 | 各國可用 golden case 驗算；合規 audit 可單元驗證 |

→ **S=1 且 E=2，雙重觸發 Use Case 升級 → 見 `step1_use_cases.md` §UC-4**

---

## Story 5：合規子系統整合（4 套標準、季度 audit）

**身為**（As a）[[P_global_admin]] 全球營運主管，
**我想要**（I want to）讓系統自動產生 4 套合規標準（含 GDPR、SOC2 等）之季度 audit 報告，
**以便於**（so that）季度 audit 不再需要人工從 5 系統手動拼湊證據 [[P_compliance_pipeline]] [[B_megaproject]]。

#### 驗收條件（Acceptance Criteria）

**Scenario 1**：季度自動產出 audit 報表
- **Given**（假設）季度結算日；4 套合規標準之檢核規則皆已配置
- **When**（當）排程觸發合規報告生成
- **Then**（則）系統產出 4 份 audit 報告（每標準 1 份）；每份包含可追溯回原始 event 之 evidence trail；報告產出時間 < 30 分鐘

**Scenario 2**：發現違規事件
- **Given**（假設）規則檢核發現某事件違反 SOC2 控制項
- **When**（當）報告生成階段該事件被命中
- **Then**（則）報告於該節以 `severity=high` 標示；同時觸發即時告警 channel；事件於 dashboard 之合規分頁高亮顯示

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 2 | 合規規則必須查 5 子系統 event log → 強相依於其他 4 connector 之上線資料 |
| N (Negotiable)  | 4 | 描述意圖；規則引擎、報表格式皆未綁 |
| V (Valuable)    | 4 | 已錨定 [[P_compliance_pipeline]]；量化價值（季度 audit 從人工 → 自動）明確 |
| E (Estimable)   | 2 | GDPR/SOC2 控制項映射至跨 5 子系統 event 之具體形式未定；高變異 |
| S (Small)       | 1 | 4 套標準 × 跨 5 子系統 evidence 收集，多 sprint epic |
| T (Testable)    | 3 | 每條規則可單元測試；端到端需整合環境 |

→ **S=1 且 E=2，雙重觸發 Use Case 升級 → 見 `step1_use_cases.md` §UC-5**

---

## Story 6：跨子系統異常偵測 + 即時告警

**身為**（As a）[[P_global_admin]] 全球營運主管，
**我想要**（I want to）系統在跨子系統 KPI 出現異常（如：訂閱數驟降但庫存與薪資未動）時即時告警，
**以便於**（so that）月度報表不再是事後檢視，[[P_global_admin]] 可即時介入 [[B_megaproject]]。

#### 驗收條件（Acceptance Criteria）

**Scenario 1**：偵測單一 KPI 跨子系統不一致
- **Given**（假設）4 子系統 canonical store 皆已 ingest 當日 event
- **When**（當）異常偵測引擎於每 15 分鐘輪詢評估
- **Then**（則）若觸發任一 cross-domain rule（如：訂閱 +5% 但庫存出貨 -10%）→ 寫入 alert 表、推送至 [[P_global_admin]] 之 channel；端到端延遲 ≤ 5 分鐘

**Scenario 2**：偵測引擎本身故障
- **Given**（假設）異常偵測引擎於評估階段 crash
- **When**（當）監控系統 30 分鐘內未收到 heartbeat
- **Then**（則）觸發 meta-alert（「告警系統本身停擺」）；自動切換 fallback 至簡單之 threshold-only 規則維持基線偵測

#### INVEST 評分

| 維度 | 分數 (0-5) | 理由 |
|------|------------|------|
| I (Independent) | 1 | 異常偵測**必須**跨 ≥2 子系統 canonical store；無 Story 2-5 上線此 story 無資料可偵測 |
| N (Negotiable)  | 3 | 描述意圖；rule engine vs ML detector 皆可 |
| V (Valuable)    | 4 | 已錨定 [[B_megaproject]]；「即時介入」價值明確 |
| E (Estimable)   | 2 | Cross-domain rule 形狀未定（領域專家輸入未就緒）；高變異 |
| S (Small)       | 2 | 規則框架 + 至少 5-10 條跨域規則初版，多 sprint |
| T (Testable)    | 3 | 規則可單元測試；端到端需整合環境 |

→ **S=2 且 E=2，雙重觸發 Use Case 升級 → 見 `step1_use_cases.md` §UC-6**

---

## INVEST 評分總覽

| Story | I | N | V | E | S | T | 升級至 UC？ |
|---|---|---|---|---|---|---|---|
| 1 統一 dashboard | 1 | 4 | 5 | **2** | **1** | 3 | ✅ UC-1（S=1、E=2） |
| 2 訂閱整合 | 3 | 4 | 3 | **2** | **1** | 4 | ✅ UC-2（S=1、E=2） |
| 3 庫存（含 COBOL）| 3 | 3 | 3 | **1** | **1** | 2 | ✅ UC-3（S=1、E=1，**最高風險**） |
| 4 薪資（7 國稅制）| 3 | 4 | 3 | **2** | **1** | 3 | ✅ UC-4（S=1、E=2） |
| 5 合規（4 標準）| 2 | 4 | 4 | **2** | **1** | 3 | ✅ UC-5（S=1、E=2） |
| 6 異常偵測 | 1 | 3 | 4 | **2** | **2** | 3 | ✅ UC-6（S=2、E=2） |

**6 / 6 stories 皆觸發 Use Case 升級** — 此為預期結果：Step 0 之功能需求段將 18-24 個月、5 子系統之 epic 壓入單一段落，任何據此萃取之 story 都會超出單 sprint 範圍。本步驟**未**在 Step 1 層硬拆，遵守 SKILL.md §1e — 拆解工作於 Use Case 之「預估拆解」段宣告，並於 Step 6 `implement-agile` 才實際排程（Rule 1：specs only）。

---

## 給 CP1 的提醒

- 本批 stories 對應之 5 子系統 + 1 dashboard + 1 異常偵測，全數因 S/E ≤2 升級至 Use Case。
- 建議於 CP1 與使用者核對：是否該回頭壓縮 [[B_megaproject]] 範圍（例如先做 MVP：只整合訂閱 + 庫存 + dashboard），而非企圖一次性涵蓋 5 子系統？此決策超出 Step 1 範疇，留給 CP1 處置。
