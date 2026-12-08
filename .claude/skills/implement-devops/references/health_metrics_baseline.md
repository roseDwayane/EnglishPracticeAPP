# Health Metrics Baseline

What to monitor in production + threshold guidance. Load this in Phase C.

## The DORA Four Key Metrics

Google's DORA (DevOps Research and Assessment) program identified four metrics that distinguish elite from low-performing engineering organizations. Use these as the spine of your Health Metrics section.

### 1. Deploy Frequency

**Definition**: how often the team successfully deploys to production.

**Computation**: count of production deployments per time window (week or day).

**Targets**:
- Elite: multiple per day
- High: weekly to daily
- Medium: weekly to monthly
- Low: less than monthly

**Tooling**: GitHub Actions / GitLab CI deployment logs; or DORA-specific dashboards (Sleuth, Apidog).

### 2. Lead Time for Changes

**Definition**: from first commit to running in production.

**Computation**: median(commit_time → deploy_time) across recent deployments.

**Targets**:
- Elite: < 1 hour
- High: < 1 day
- Medium: 1 day to 1 week
- Low: > 1 week

**Tooling**: Linear / Jira + Git log analysis; commercial dashboards aggregate this.

### 3. Change Failure Rate

**Definition**: percentage of production changes that result in a rollback or hotfix.

**Computation**: failed_deploys / total_deploys × 100%

**Targets**:
- Elite: 0-15%
- High: 16-30%
- Medium / Low: 31-45%+

**Tooling**: incident tracking (PagerDuty / Opsgenie) + deploy tagging.

### 4. Mean Time To Recovery (MTTR)

**Definition**: from incident detection to service fully restored.

**Computation**: average over incidents in time window.

**Targets**:
- Elite: < 1 hour
- High: < 1 day
- Medium: 1 day to 1 week
- Low: > 1 week

**Tooling**: PagerDuty / Opsgenie / Linear incident records.

## SLA (Service Level Agreement)

**Definition**: uptime commitment to users.

**Standard targets**:
- Three Nines (99.9%): ~ 8.76 hours/year downtime
- Four Nines (99.99%): ~ 52.6 min/year downtime
- Five Nines (99.999%): ~ 5.26 min/year downtime

**Tooling**: synthetic monitors (Pingdom / UptimeRobot) + real user monitoring (Sentry / Datadog).

**Scale calibration**:
- L0 internal CLI: SLA = "best effort, no commitment"
- L1 web app: 99.9% (three nines)
- L2 production system: 99.99%+ depending on business criticality

## Error Rate

**Definition**: percentage of failed requests.

**Computation**: failed_requests / total_requests × 100%

**Targets**:
- Healthy: < 0.1%
- Warning: 0.1% - 1%
- Red: > 1%

**Tooling**: APM solutions (Sentry / Datadog / New Relic).

## Composite scorecard for `step5_devops_strategy.md`

Recommended Health Metrics table at L1:

```markdown
| 指標 | 計算方式 | 合格閾值 | 紅燈閾值 | 觀測工具 |
|------|---------|---------|---------|---------|
| Deploy Frequency | deploys/week | ≥ 1/week | < 1/month | GitHub Actions |
| Lead Time | commit → prod median | < 1 day | > 1 week | Linear + git log |
| Change Failure Rate | failed_deploys / total | < 15% | > 30% | PagerDuty + deploy tags |
| MTTR | incident → recovered avg | < 1 hour | > 4 hours | PagerDuty |
| SLA uptime | (total - down) / total | ≥ 99.9% | < 99% | UptimeRobot |
| Error Rate | failed / total requests | < 0.1% | > 1% | Sentry |
```

## L0 calibration: when metrics don't apply

For L0 single-developer local CLI tools, the table becomes:

```markdown
| 指標 | 適用？ | 替代措施 |
|------|------|---------|
| Deploy Frequency | ❌ 不適用 | git tag 標版本 |
| MTTR | ❌ 不適用 | manual fix on next session |
| SLA uptime | ❌ 不適用（本機 CLI 無 server） | — |
| Error Rate | ✅ 簡化版 | pytest 失敗率，目標 0% |
```

Honest "不適用" beats fabricated numbers for L0.

## L2 calibration: per-context budgets

L2 projects with multiple Bounded Contexts split metrics per context:

| Bounded Context | Error Budget (monthly) | SLA |
|---|---|---|
| Subscription Lifecycle | < 5 min downtime / month | 99.99% |
| Notification Hub | < 1 hour downtime / month | 99.9% |
| Audit Engine | < 1 day downtime / month | 99% (lower criticality) |

This is "error budget" thinking from Google SRE.
