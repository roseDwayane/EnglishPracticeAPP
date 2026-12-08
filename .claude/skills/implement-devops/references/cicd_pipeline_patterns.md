# CI/CD Pipeline Patterns

The four canonical deployment strategies + when to pick each. Load this in Phase B3.

## Trunk-Based Deployment

**When**: small teams (1-5 devs), L0 projects, continuous learning of unknowns.

**How it works**: single `main` branch; PRs merge to main; CI auto-deploys to staging on every merge; production deploy is manual button.

**Pros**: simplest, fastest feedback loop, no merge debt
**Cons**: no parallel release tracks; unfit for slow-cadence enterprise releases

**SCHOLAR fit**: most research satellites at L0/L1.

## GitFlow

**When**: enterprise with planned release trains, multiple long-lived versions in production.

**How it works**: `develop` ← feature/* branches; `release/X` cut periodically; `main` only takes release/* and hotfix/*; tags mark production versions.

**Pros**: clear release windows, parallel maintenance of N versions
**Cons**: heavy, merge complexity, slow

**SCHOLAR fit**: rarely. Maybe L2 multi-team satellites.

## Blue-Green Deployment

**When**: zero-downtime is mandatory; one-shot version switch.

**How it works**: maintain two identical production environments (blue + green). Deploy new version to green; smoke-test; flip load balancer; blue becomes the rollback target.

**Pros**:
- Zero downtime (per Step 4 DoD)
- Instant rollback (just flip the LB)
- Smoke-tested in production-identical env before traffic

**Cons**:
- 2x infrastructure cost
- Hard for stateful services (DB schema changes need extra care)

**SCHOLAR fit**: ML inference services, L1 web apps with uptime SLA.

## Canary Deployment

**When**: traffic-shifted progressive rollout; want to AB-test new version against a small slice.

**How it works**: deploy new version alongside old; route 1% → 5% → 25% → 100% traffic over time; metrics-driven auto-rollback if error rate spikes.

**Pros**:
- Risk-bounded: only 1% of users see new version initially
- Real-traffic validation before full rollout
- Naturally combines with feature flags

**Cons**:
- Needs sophisticated routing (Istio / linkerd / Cloudflare Workers)
- Requires solid metrics tooling (Sentry / Datadog) to drive rollback
- Harder for ML model rollouts (need shadow-mode evaluation, not just error rate)

**SCHOLAR fit**: L2 production systems, high-traffic ML inference.

## Decision matrix

| Factor | Trunk | GitFlow | Blue-Green | Canary |
|---|---|---|---|---|
| Team size | 1-5 | 5+ | any | any (best with ≥5) |
| Release cadence | continuous | scheduled | continuous | continuous |
| Downtime tolerance | low | low | zero | zero |
| Infrastructure cost | 1x | 1x | 2x | 1.1-2x |
| ML inference fit | ✅ | ❌ | ✅ | ✅ (with shadow eval) |
| Recommended for L0 | ✅ | ❌ | ❌ | ❌ |
| Recommended for L1 | ✅ | – | ✅ | – |
| Recommended for L2 | – | ✅ | ✅ | ✅ |

## Pipeline stage standard breakdown

A canonical "Full pipeline" runs these stages in order:

1. **Static checks** (30s) — linting, formatting, type checking, import-linter, SAST
2. **Unit tests** (1-2 min) — Domain + Application layers (per Step 5 § Test Pyramid)
3. **Integration tests** (3-5 min) — Adapter layer with testcontainers
4. **Acceptance tests** (2-3 min) — BDD scenarios from Step 1
5. **Performance smoke** (1 min) — basic latency / throughput check
6. **Build artifact** (1 min) — Docker image / Python wheel / .pt checkpoint
7. **Deploy staging** (2-3 min) — push to staging environment
8. **Health check** (30s) — verify staging boots and responds

Total target: **< 15 minutes** for Full pipeline. Above 30 min = engineering productivity killer.

## Anti-patterns to avoid

- Running full e2e suite on every PR push (too slow → devs skip CI locally)
- No staging environment (deploying directly to production is L0 only)
- No rollback procedure documented (rollback is part of deployment strategy, not afterthought)
- Health checks that only check uptime (need behavioral check — call an endpoint with known input)
