# Unsupported Claims Log

| Step | Section | Claim (excerpt) | Severity | Disposition |
|------|---------|-----------------|----------|-------------|

Step 0 掃描：無未錨定論述。
Step 1 掃描：無新增未錨定論述。
Step 2 掃描：無新增未錨定論述。
Step 3 掃描：無新增未錨定論述（L0 級別，僅產出 Bounded Context 名稱與 mapping，全數具備 `[[CARD_ID]]` 錨點；Aggregate / Glossary / Events 明確標示為 L0 跳過，無需錨定）。
Step 4 掃描：無新增未錨定論述。所有量化 DoD 閾值（INVEST ≥ 90%、Domain coverage ≥ 80%、unit test < 5s、mock = 0、Abstract 抽取準確率 ≥ 90%、端到端 < 10 秒）皆有 `implement.md` § SDLC 基線或 [[step1_user_stories.md]] Story Scenario 來源；所有 L0 省略項目（ARB 形式審查、SAST、SLA、MTTR、零停機部署、PagerDuty）皆有明示理由（單人專案 / CLI 工具 / 本機批次），非未錨定論述。
Step 5 掃描：無新增未錨定論述。所有量化閾值（Domain coverage ≥ 80% / unit test < 5s / mock = 0 / Story 1 ≥ 90% / 端到端 < 10s）皆轉引自 [[step4_sdlc_dod.md]] § 三；部署策略 Trunk-Based 之決策錨定 `references/cicd_pipeline_patterns.md` § Decision Matrix（L0 唯一 ✅）；DORA 4 指標於 L0 不適用之裁切錨定 `references/health_metrics_baseline.md` + [[step4_sdlc_dod.md]] § 三；所有「不適用」/「省略」項目皆有明示理由（單人 / CLI / 本機批次 / 無網路 IO / 無遠端 CI / 無 production deploy），非未錨定論述。
