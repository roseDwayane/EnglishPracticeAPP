# DoD Quantification — How to measure each threshold

For each DoD criterion in `step4_sdlc_dod.md`, you need to specify the **tool / measurement method**. This file lists canonical measurement approaches per criterion type.

Load this when you're writing a DoD and unsure how to make it measurable.

## INVEST 達標率

**Definition**: percentage of user stories scoring ≥ 3 on Small AND ≥ 3 on Estimable.

**Computation**: `n_stories_with_S≥3_and_E≥3 / total_story_count × 100%`

**Source**: Step 1 `step1_user_stories.md` INVEST tables.

**Typical target**: ≥ 90% for L1+ projects.

## Architecture Review Board (ARB) 通過

**Definition**: at least one senior engineer (not the original author) formally approves the architecture spec.

**Measurement**: explicit sign-off note in `step2_architecture_layers.md` or a separate `architecture-review.md` with reviewer name + date.

**Source**: project policy / `implement.md` § 系統設計.

## 依賴規則違規

**Definition**: count of `import` statements that violate the Onion dependency direction (outer → inner).

**Measurement tools** (for L1+):
- Python: `import-linter` (declarative contracts) or `pytest-arch`
- TypeScript: `eslint-plugin-boundaries` or `dependency-cruiser`
- Generic: AST-based custom script per Step 2's layer table

For Step 4's purposes, this is a forward-looking DoD — Step 2's prompt-based check already runs the analysis; actual CI enforcement is Step 5's territory.

**Typical target**: 0 red violations; yellow violations documented.

## Code Review 通過率

**Definition**: percentage of merged PRs that received ≥ 1 non-author approval before merge.

**Measurement**: GitHub / GitLab / Bitbucket built-in PR analytics.

**Typical target**: 100% (no PR merges without review).

## Static Analysis (SonarQube / Pylint / ESLint)

**Definition**: count of "severe" code-quality issues across the codebase.

**Tools by language**:
- Python: SonarQube, Pylint, Ruff
- TypeScript / JavaScript: ESLint (with severity-tagged rules), SonarQube
- Multi-language: SonarQube, CodeClimate

**Typical target**: 0 "blocker" / "critical" issues; "major" issues documented with TODOs.

## SAST (Static Application Security Testing) 漏洞

**Definition**: count of critical / high security vulnerabilities found by SAST scanning.

**Tools**:
- Open source: Bandit (Python), Brakeman (Ruby), gosec (Go)
- Commercial: Snyk, Veracode, Checkmarx
- GitHub: CodeQL (built-in)

**Typical target**: 0 critical, 0 high; medium documented.

## 測試覆蓋率

**Definition**: percentage of code lines / branches executed by the test suite.

**Tools**:
- Python: `coverage.py` + `pytest-cov`
- TypeScript / JS: Vitest (built-in), Jest (built-in), c8
- Generic: lcov + Codecov / Coveralls dashboards

**Typical targets** (Step 4 baseline; Step 5 will refine per layer):
- Core Domain layer: ≥ 80%
- Overall project: ≥ 60%

**Note**: Step 4 just states the overall target; Step 5 will produce per-layer test pyramid with separate coverage targets per Onion layer.

## BDD 驗收腳本通過率

**Definition**: percentage of Gherkin scenarios (from Step 1) automated as tests AND passing in CI.

**Tools**:
- Python: `behave`, `pytest-bdd`
- Java: `Cucumber-JVM`
- JavaScript: `cucumber-js`

**Typical target**: 100% of P0 scenarios automated + green; P1/P2 scenarios automated within sprint cadence.

## 效能基準

**Definition**: latency / throughput / resource usage against quantified thresholds.

**Tools**:
- Load testing: Locust, k6, JMeter
- Profiling: py-spy, perf, pprof
- ML-specific: MLPerf benchmarks, custom training-time + inference-latency suites

**Typical metrics**:
- API latency: P50, P95, P99 percentiles
- Throughput: requests-per-second under target concurrency
- ML training: time to convergence; cost per epoch
- ML inference: tokens/sec; batch latency

**Note**: actual baseline numbers come from the project's hypothesis spec or non-functional requirements; Step 4 just enforces "thresholds defined and met".

## SLA (Service Level Agreement) — uptime

**Definition**: percentage of time the service responds successfully within latency targets.

**Computation**: `(total_time - downtime) / total_time × 100%` over rolling 30-day window.

**Standard targets**:
- Three Nines (99.9%): ~ 8.76 hours/year downtime budget
- Four Nines (99.99%): ~ 52.6 min/year
- Five Nines (99.999%): ~ 5.26 min/year (typically only mission-critical)

**Measurement**: synthetic monitoring (e.g., Pingdom, UptimeRobot) + real user monitoring (Sentry, Datadog).

## MTTR (Mean Time To Recovery)

**Definition**: average duration from incident detection to service fully restored.

**Computation**: average over incidents in time window.

**Standard targets**:
- Web services: < 1 hour
- Internal tools: < 4 hours
- Research prototypes: < 24 hours (or "best effort")

**Measurement**: PagerDuty / Opsgenie / Linear incident metadata; manual log analysis if no on-call tooling.

## 零停機部署 (Zero-Downtime Deployment)

**Definition**: deploying new versions without any user-visible service interruption.

**Validation**: synthetic monitor or load test running across the deploy window MUST show no failed requests.

**Implementation patterns** (Step 5 will detail):
- Blue-green deployment
- Canary release with traffic shifting
- Rolling update with health checks

## When DoD thresholds genuinely don't apply

For small L0 projects, some DoDs are overkill. It's OK to say:
> "本專案規模 L0，SLA 不適用（單一研究者本機執行）。"

Honest "not applicable" beats fabricated targets.

## What NOT to write as DoD

Avoid:
- "Done when it works" — not measurable
- "Performance is good" — no number
- "Tests pass" — which tests? what percentage?
- "Code quality high" — by what tool / threshold?

Always pair a verb with a number or pass/fail criterion.
