# SDLC 5 Stages — Operational Reference

Operationalized version of `implement.md` § Engineering Process. Load this in Phase A when you're unsure what counts as a Deliverable for a given stage.

## Stage 1 — 需求工程 (Requirements Engineering)

**Definition**: turning fuzzy user needs into machine-readable specifications with traceable acceptance criteria.

**Typical Deliverables**:
- User Stories (from Step 1)
- Use Case specs for oversized stories (Step 1's UC files)
- INVEST scores per story (Step 1)
- BDD scenarios (Given-When-Then) per story (Step 1)
- PRD (Product Requirements Document) — if the organization requires one separately from user stories
- Stakeholder sign-off record

**Typical DoD criteria**:
- ✅ INVEST 達標率 ≥ 90% (S/E ≥ 3 之 story 佔總 story 數 ≥ 90%)
- ✅ 所有 user story 都有對應 BDD scenarios
- ✅ 利害關係人簽核完成（PRD 或 user story 集 sign-off）
- ✅ Traceability matrix 建立（每個需求對應未來測試案例）

**Source**: `implement.md` § 需求工程 — INVEST 達標率, sign-off, traceability

## Stage 2 — 系統設計 (System Design)

**Definition**: turning requirements into a technical architecture with explicit API contracts and module boundaries.

**Typical Deliverables**:
- Onion architecture 4-layer mapping (Step 2)
- Framework Survey + Primary framework choice (Step 2)
- Dependency check + Unplug Test results (Step 2)
- Bounded Contexts (Step 3)
- Aggregate Roots + invariants (Step 3, L1+)
- Ubiquitous Language glossary (Step 3, L1+)
- API contracts (OpenAPI / Swagger specs for external boundaries)
- Database schema design (if applicable)

**Typical DoD criteria**:
- ✅ Architecture Review Board (ARB) 通過 — 由非作者 senior engineer 審查
- ✅ 依賴規則檢查 0 紅燈違規（per Step 2 §D1）
- ✅ Unplug Test Q1/Q2/Q4 全綠
- ✅ API 合約已發布（OpenAPI YAML / GraphQL schema 等）
- ✅ Bounded Context 與 user story group 1:1 對應（無 orphan story / 無 orphan context）

**Source**: `implement.md` § 系統設計 — ARB 通過、無違規、API 合約

## Stage 3 — 開發實作 (Implementation)

**Definition**: writing the code that implements the design.

**Typical Deliverables**:
- Domain layer modules (per Step 2 § layer table)
- Application layer + Adapter modules
- Framework / Driver layer wrappers
- Migration scripts (DB / data)
- Documentation (docstrings, READMEs)

**Typical DoD criteria**:
- ✅ Code Review 100% 通過 — 每個 PR 至少 1 位 non-author reviewer approve
- ✅ Static analysis (SonarQube / Pylint / ESLint) 0 嚴重 issue
- ✅ SAST (Snyk / Bandit) 0 critical 安全漏洞
- ✅ 程式碼覆蓋率達標（核心 Domain layer ≥ 80%；細節留 Step 5）
- ✅ Module 命名一致 Ubiquitous Language glossary（per Step 3）

**Source**: `implement.md` § 開發實作 — Code Review、static analysis、零嚴重漏洞

**Note**: detailed test pyramid (per-layer coverage targets) is Step 5's territory; here we just say "core domain ≥ 80%".

## Stage 4 — 系統測試 (Testing)

**Definition**: scientific validation that the system does the right thing (Validation) and does it right (Verification).

**Typical Deliverables**:
- Unit test suite (per Onion layer)
- Integration test suite (Adapter ↔ external systems)
- Acceptance test suite (BDD scenarios from Step 1 → automated tests)
- Performance test results (load / stress / latency benchmarks)
- Test coverage reports

**Typical DoD criteria**:
- ✅ 核心 Domain layer 單元測試覆蓋率 ≥ 80%
- ✅ BDD 驗收腳本（per Story Scenarios）全綠
- ✅ 效能基準達標：Latency P99 < 預定閾值 / Throughput ≥ 目標 TPS
- ✅ 0 unresolved P0 / P1 bug at release time

**Source**: `implement.md` § 系統測試 — 覆蓋率 ≥ 80%、BDD 全綠、效能達標

**Note**: per-layer test pyramid (Domain pure unit, Application mocked, Adapter integration) detail is Step 5's territory.

## Stage 5 — 部署維運 (Deployment & Operations)

**Definition**: shipping the tested system into production and keeping it healthy.

**Typical Deliverables**:
- Production-ready artifact (Docker image / Python wheel / .pt checkpoint)
- Deployment runbook
- Monitoring / alerting setup
- Rollback procedure
- Incident response playbook

**Typical DoD criteria**:
- ✅ 零停機部署 (Zero-Downtime Deployment) 演練通過
- ✅ SLA target 達標：uptime ≥ 99.9% (Three Nines) — 或專案約定之 SLA
- ✅ MTTR (Mean Time To Recovery) < 1 小時（或專案閾值）
- ✅ 部署後 health check 全綠 + 監控告警已上線
- ✅ Rollback 演練通過

**Source**: `implement.md` § 部署維運 — 零停機、SLA 99.9%、MTTR < 1h

**Note**: detailed CI/CD pipeline topology and health metrics are Step 5's territory.

## How to fill a stage in `step4_sdlc_dod.md`

For each stage, look at:
1. **Upstream artifacts** (Step 1/2/3) — what's already produced?
2. **Downstream artifacts** (still to come in Step 5/6) — what will be produced later but planned now?
3. **Typical DoD** (above lists) — pick 3-5 criteria that fit the project's L level

Don't aim for completeness; aim for honesty. If your L0 project doesn't need ARB review, say "本專案規模 L0 → ARB 流程省略，由 PI 自行 sign-off". Don't add fake DoDs just to look thorough.

## Stage-by-L-level scaling

| Stage | L0 expectations | L1 expectations | L2 expectations |
|---|---|---|---|
| Requirements | 1-2 paragraph spec | INVEST scored stories + BDD | + 完整 PRD + stakeholder formal sign-off |
| System Design | 1 sketch diagram | Full Onion + BC + Aggregates | + Context Map + Domain Events specs |
| Implementation | Code review by ≥1 person | Code review + SAST + static analysis | + cross-team review + ADR documents |
| Testing | Unit tests + manual smoke | + BDD automated + integration | + load/stress/chaos engineering |
| Deployment | Manual deploy + uptime monitoring | + CI/CD + zero-downtime + SLA | + canary / blue-green + multi-region |
