# Step 0 — 三維需求拆解（MegaProject 商業營運整合）

> **來源假說**：`10_Research/megaproject_brief.md`
> **鎖定 Knowledge 範圍**：`20_Knowledge/B_megaproject.md` + 5 張子系統 P 卡

---

## 一、功能需求維度（Functional Requirements）

本系統服務於 [[P_global_admin]] 全球營運主管。他們目前須跨 5 套既有系統手動產出月度報表（每月 40 小時），且 [[B_megaproject]] 明確定義須在 18-24 個月內**完整整合**訂閱（[[P_subscription_pipeline]]，含 4 套外部閘道 + SAP CRM）、庫存（[[P_inventory_pipeline]]，含 8 倉庫 + 3 WMS 含 1998 legacy）、薪資（[[P_payroll_pipeline]]，7 國稅制 + GDPR/SOC2）、合規（[[P_compliance_pipeline]]，4 套標準需季度 audit）四大子系統並同時提供統一 dashboard、即時告警、跨子系統異常偵測、自動審計報告生成、跨國貨幣與時區同步、單一登入、角色權限細粒度控制、行動端、API、報表匯出等核心能力。價值：將 [[P_global_admin]] 月度報表時間從 40 小時降至 < 2 小時 [[B_megaproject]]。

## 二、系統架構維度（System Architecture）

核心領域邏輯：跨 5 子系統之 canonical data model、跨幣別與時區轉換、異常偵測引擎。應用層：5 個 connector + 1 統合 query 引擎 + 報表生成 + 告警分發。基礎設施：預期 Kafka + 跨 region replication + 1998 WMS 之 COBOL bridge + SAP integration adapter，待 Step 2 framework survey 決定。

## 三、工程過程維度（Engineering Process）

完整五階段 SDLC，18-24 個月。主要風險：(a) 1998 WMS 需 COBOL bridge，少有現成框架；(b) 7 國稅制變動每年皆有調整，需可組態化規則引擎；(c) GDPR/SOC2 audit 影響部署與 logging 設計；(d) SAP CRM 整合須遵循 SAP partner 合約。

---

## 2D Intuitive Seeds

> ⚠️ 本段為 LLM 初步直覺，可能含幻覺；正式版在 Step 3/5/6 完成。

### DDD Seed
預估 5 個 Bounded Context 各對應一子系統 + 1 個 Integration Hub（derived from [[B_megaproject]] 五子系統定義）
→ Refined in `step3_ddd_model.md`

### DevOps Seed
測試金字塔須涵蓋 4 套合規驗證；CI/CD 含 staging 跨 region drill（derived from [[P_compliance_pipeline]] + [[P_payroll_pipeline]]）
→ Refined in `step5_devops_strategy.md`

### Agile Seed
預估 ~40 sprint（18 個月 / 2 週），核心 critical path：訂閱 → 庫存 → 薪資 → 合規 → 整合 dashboard (derived from [[B_megaproject]])
→ Refined in `step6_sprint_plan.md`
