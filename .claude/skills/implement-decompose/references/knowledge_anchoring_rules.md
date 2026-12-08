# Knowledge Anchoring Rules (L1 / L2 / L3)

This file is the authoritative spec for how `step0_three_dim_decomposition.md` cites the Knowledge base. Load when you're deciding whether a particular claim needs a `[[CARD_ID]]` reference.

## Why anchoring matters

The `/implement` family treats `20_Knowledge/` as the satellite's source of truth for domain knowledge. Without explicit anchoring, the LLM tends to invent plausible-sounding-but-false domain claims (wrong users, fabricated metrics, made-up workflows). Anchoring forces every domain claim to be grounded.

The trade-off: anchoring everything would be too heavy and would block legitimate inference. So we use a three-tier system.

## The three tiers

### L1 — Strong anchoring (mandatory)

Use L1 when the claim is a **domain fact** that should be verifiable in the Knowledge base.

Required format: `[[CARD_ID]]` inline, OR a citation immediately following the claim.

L1 is required for:
- Naming the **target user** of a User Story (Step 1)
- Stating the **value** a feature delivers (Step 1)
- Naming a **domain concept** in architecture layers (Step 2)
- Naming a **Bounded Context** or **Aggregate Root** (Step 3)
- Setting a **DoD quantitative threshold** that comes from domain knowledge (Step 4)

Example (good):
> "本系統服務臨床 EEG 研究者 [[B04_LEM_system]]..."

Example (bad — L1 missing):
> "本系統服務臨床 EEG 研究者..."  ← no anchor, where did the user persona come from?

### L2 — Weak anchoring (allowed for derived claims)

Use L2 when the claim is a **logical inference** from two or more anchored claims. The claim itself isn't directly in any single card, but it's derivable.

Required format: write the claim, then add "(derived from [[A]] + [[B]])" or similar lineage note.

L2 is appropriate for:
- 2D Intuitive Seeds (DDD / DevOps / Agile) at Step 0c
- INVEST scoring rationale (Step 1)
- Cross-context implications (Step 3)
- Sprint dependency reasoning (Step 6)

Example (good):
> "DDD Seed: 預期 2 個 Bounded Context — Pretraining Pipeline 與 Evaluation Harness (derived from [[F20_LEM_Pretraining_Data_Engineering]] + [[F25_LEM_Evaluation_Benchmarking]])"

Example (bad — L2 without lineage):
> "DDD Seed: 預期 2 個 Bounded Context..." ← inference without saying where it came from

### L3 — No anchoring needed

L3 is for claims that are **pure language conventions, engineering generalities, or syntax**. They don't depend on the satellite's domain.

L3 is appropriate for:
- The definition of "User Story" or "Gherkin" or "INVEST" itself
- Onion-architecture layer definitions
- CI/CD pipeline pattern names (trunk-based, GitFlow, blue-green)
- Mathematical or programming notation

Example (no anchor needed):
> "INVEST 是 Independent / Negotiable / Valuable / Estimable / Small / Testable 的縮寫。"

## Decision tree

```
Is the claim a domain fact (a thing about the user's problem space)?
├── Yes → L1 required. Find or create a [[CARD]] reference.
└── No → Is the claim a logical inference from anchored claims?
    ├── Yes → L2 acceptable. Write lineage in parentheses.
    └── No → Is the claim a pure engineering / syntax convention?
        ├── Yes → L3, no anchor needed.
        └── No → Probably hallucinating. Stop and reconsider.
```

## What to do when the Knowledge base lacks coverage

If a domain claim genuinely cannot be anchored (because no card covers it yet), **do not fabricate**. Instead:

1. State the claim with `[L1-missing]` flag prepended, e.g., `[L1-missing] 本系統需服務跨醫院聯邦學習場景...`
2. Add a row to `_unsupported_claims.md` so the user sees it at CP1
3. At CP1 the user picks: write a new Knowledge card, downgrade to L2 with explicit reasoning, or drop the claim entirely

This keeps the spec honest about its coverage gaps rather than papering over them.

## Common anti-patterns to avoid

**Decorative anchoring** — sprinkling `[[X]]` references that don't actually support the claim. Reviewers can spot this; it erodes trust in all anchoring.

**Single-card overuse** — citing the same card for unrelated claims. If everything traces to one card, the Knowledge scope is probably too narrow.

**Anchoring engineering generalities** — citing a card to support "we use INVEST scoring". INVEST is L3; it doesn't need a domain anchor.

**Skipping L2 lineage** — Seeds without "derived from ..." are unreviewable. Force yourself to write the lineage even if it feels obvious.
