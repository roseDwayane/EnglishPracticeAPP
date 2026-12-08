# Unsupported Claims Log

| Step | Section | Claim (excerpt) | Severity | Disposition |
|------|---------|-----------------|----------|-------------|

Step 0 掃描：無未錨定論述。
Step 1 掃描：無新增未錨定論述。
Step 2 掃描：無新增未錨定論述。
Step 3 掃描：無新增未錨定論述（L0 級別，僅產出 Bounded Context 名稱與 mapping，全數具備 `[[CARD_ID]]` 錨點；Aggregate / Glossary / Events 明確標示為 L0 跳過，無需錨定）。
Step 4 掃描：無新增未錨定論述。所有量化 DoD 閾值（INVEST ≥ 90%、Domain coverage ≥ 80%、unit test < 5s、mock = 0、Abstract 抽取準確率 ≥ 90%、端到端 < 10 秒）皆有 `implement.md` § SDLC 基線或 [[step1_user_stories.md]] Story Scenario 來源；所有 L0 省略項目（ARB 形式審查、SAST、SLA、MTTR、零停機部署、PagerDuty）皆有明示理由（單人專案 / CLI 工具 / 本機批次），非未錨定論述。
Step 6 掃描：無新增未錨定論述。所有 sprint 排序依據對應 `step1_user_stories.md` 之 INVEST 實測分數與 Story 3「需 Story 1, 2」之依賴明示；所有 sprint goal 為 demo-able 句式；velocity baseline 明示為「Sprint 1 才建立」未提前假設；所有 L0 省略項目（planning poker、daily standup、Code Review SLA、CI pipeline 端到端時間、MTTR / SLA uptime）皆有明示理由（單人 / 無 PR / 無 CI / CLI 工具），非未錨定論述。
