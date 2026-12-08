# Evolution Triggers — When to upgrade DDD level

Behavioral signals that say "your current level (L0 / L1) is no longer enough — upgrade." Each trigger cites the published reference behind it (Fowler / Vernon / Evans / Ford) so a reviewer can verify the reasoning.

## Why "triggers" rather than thresholds

Story count alone is a weak signal. A 5-story project that integrates with 4 external systems is genuinely L1+ work; a 12-story CRUD app is honestly L0. Triggers describe **the moment when the architecture starts paying a cost** for being under-leveled. They make the upgrade decision rooted in observed pain, not in a counter.

## L0 → L1 triggers

These are the signals that "Sketch is no longer enough; you need Aggregates + Glossary."

### T1.1 — Vocabulary divergence
**Signal**: the same concept is named differently in 2+ user stories or onion modules (e.g., `Trial` in story 3, `EEGEpoch` in story 5, both pointing at the same entity).

**Source**: Evans, *Domain-Driven Design* (2003), Ch. 2 "Ubiquitous Language" — when team members coin synonyms, the project has outgrown ad-hoc naming.

**What changes at L1**: Ubiquitous Language glossary forces canonical names; aliases are tracked as deprecated.

### T1.2 — Cross-context mutation
**Signal**: a story requires modifying an entity that "belongs to" two different bounded contexts (e.g., a checkpoint released by Pretraining is also mutated by Evaluation when it adds metrics).

**Source**: Vernon, *Implementing Domain-Driven Design* (2013), Ch. 10 "Aggregates" — uncontrolled cross-context mutation is the canonical sign that Aggregates are missing.

**What changes at L1**: Aggregate Root + Repository ABC define who can mutate what; cross-context interaction becomes explicit (often via Domain Events at L2).

### T1.3 — Test brittleness from missing invariants
**Signal**: domain unit tests start mocking 3+ external collaborators just to verify a business rule. Or worse: production bugs come from "this state shouldn't be possible".

**Source**: Vernon, *Implementing DDD* Ch. 10, on consistency boundaries.

**What changes at L1**: Aggregate Roots enforce invariants at the type level, reducing test mocking and ruling out impossible states.

### T1.4 — Team size crossing 3
**Signal**: > 2 developers active on the same codebase simultaneously, OR planned to scale.

**Source**: Conway's Law (Melvin Conway, 1968) — codebases mirror team communication structure. 1-2 dev L0 works; 3+ devs need explicit context boundaries.

**What changes at L1**: Bounded Context names become hand-off documents; teams own contexts.

### T1.5 — Project lifespan crossing 6 months
**Signal**: the project is expected to live ≥ 6 months OR a paper / product depends on its reproducibility.

**Source**: Ford, *Building Evolutionary Architectures* (2017) — fitness functions and evolutionary architecture become valuable only when the project has a long enough lifespan to amortize the design overhead.

**What changes at L1**: Ubiquitous Language + Aggregates serve as documentation that survives team turnover.

## L1 → L2 triggers

These signal "Standard is no longer enough; you need Events + ACLs + Context Map."

### T2.1 — Async cross-context communication
**Signal**: 2+ contexts need to react to each other's state changes asynchronously (e.g., Pretraining completing triggers Evaluation to fetch the new checkpoint).

**Source**: Vernon, *Implementing DDD* Ch. 8 "Domain Events" — async cross-context reaction is exactly what Domain Events were designed for.

**What changes at L2**: Domain Events make the async coupling explicit; subscribers list themselves.

### T2.2 — Legacy / external integration with mismatched vocabulary
**Signal**: a context must talk to an external system (legacy WMS, Stripe API, SAP) whose vocabulary clashes with your Ubiquitous Language.

**Source**: Evans, *Domain-Driven Design* Ch. 14 "Maintaining Model Integrity" — Anti-Corruption Layer (ACL) pattern.

**What changes at L2**: ACL pattern declared in `step3_ddd_model.md`; downstream `algo-code` will know to insert translation between internal model and external.

### T2.3 — Strangler Fig replacement
**Signal**: an old subsystem is being replaced incrementally, with new code coexisting with legacy.

**Source**: Fowler, "StranglerFigApplication" (2004) — the namesake pattern requires explicit ACL between new and legacy contexts.

**What changes at L2**: Context Map shows the legacy context as "Conformist" or "ACL" relationship; migration is explicit.

### T2.4 — Multi-team contexts with independent release cycles
**Signal**: 2+ teams own different contexts, releasing independently.

**Source**: Vernon, *Implementing DDD* Ch. 3 "Context Maps" — Customer-Supplier / Open Host Service relationships clarify integration contracts.

**What changes at L2**: Context Map specifies relationship type per integration; SLAs become writable.

### T2.5 — Distributed system / microservices boundary
**Signal**: contexts are deployed as separate services with network boundary.

**Source**: Sam Newman, *Building Microservices* (2015) — bounded contexts often align with service boundaries; explicit Context Map prevents distributed-monolith antipattern.

**What changes at L2**: Context Map + Events define service-to-service contract; each context's API becomes a public artifact.

## How to apply triggers in Phase A

1. After tentatively recommending an L level from story count (per `ddd_evolution_levels.md`), scan Step 0/1/2 artifacts for trigger signals
2. For each trigger that fires, write 1 sentence in `step3_ddd_model.md` § Phase A Recommendation explaining the override:
   > "Story count = 4 → tentatively L0. But trigger T1.4 fires (4 developers active in `step1_user_stories.md` story 2's actor list) → upgrading to L1."
3. List the firing triggers in Phase F (Evolution Triggers section) so future maintainers see what was already true vs. what would trigger the next upgrade

## What's NOT a valid trigger

Avoid these false-positive patterns:
- **"L2 has cool features"** — fashion is not a trigger. Justify with pain signals.
- **"The team wants to learn DDD"** — learning is fine, but pay the cost on a project that actually warrants L2; over-engineering small projects breeds anti-DDD sentiment.
- **"The codebase might grow someday"** — speculative growth is YAGNI. Re-run Step 3 when concrete triggers fire.

## Re-running Step 3 over time

The intended flow is: ship L0 first, observe production for 1-3 months, re-run Step 3 when a trigger fires. Each rerun produces a new `step3_ddd_model.md` (timestamped) plus a `_ddd_upgrade_log.md` recording which trigger caused the upgrade.

This skill does not write the upgrade log automatically; that's for a future iteration. For now, just produce the current-level model and the trigger list.
