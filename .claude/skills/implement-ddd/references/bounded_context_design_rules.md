# Bounded Context Design Rules

How to draw the boundary lines. Load this when you're in Phase B and unsure where one context ends and the next begins.

## Two competing heuristics — use both

### Heuristic 1 — Story Grouping (functional)

Group user stories whose Given-When-Then scenarios manipulate the **same vocabulary** and **same business rules**.

Mechanically:
- For each user story, list the domain nouns it touches (from the "When" / "Then" clauses)
- Stories whose noun-sets overlap heavily belong in one context
- Where the noun-set changes (e.g., from `EEGSegment / PhonemeOnset` to `Checkpoint / BLEU-1`), there's a boundary

### Heuristic 2 — Onion-Layer Cohesion (architectural)

Group user stories whose implementation lives in **the same Onion clusters** (from Step 2).

Mechanically:
- For each user story, list which Domain modules and which Application modules it activates
- Stories activating disjoint modules belong in different contexts
- A context that spans 4+ modules in Domain Layer is suspect — it's probably 2 contexts

### Cross-check the two heuristics

If Story Grouping says "3 contexts" but Onion-Layer Cohesion says "2 contexts", you've found a tension worth recording:
- Are 2 stories accidentally sharing a Domain module that shouldn't be shared? (→ separate the module, 3 contexts)
- Or are the 3 vocabularies actually one ubiquitous vocabulary? (→ merge, 2 contexts)

Write the resolution in `step3_ddd_model.md` § 衝突點 if it required judgement.

## Boundary smell tests

Apply these AFTER drafting boundaries. If any test fails, redraw.

### Test 1 — One context, one team-mental-model
A team member should be able to describe what one context does in 1-2 sentences without using "and also" or "as well as". If you need conjunctions, you're describing 2 contexts.

### Test 2 — Bounded ≠ "Big bucket"
If 60%+ of stories land in one context, the context is too big. Re-split.

### Test 3 — No context with <2 stories (L1+)
A context with 1 story is overhead. Either merge into a neighbor or downgrade to L0.

### Test 4 — Knowledge anchor exists per context
Every Bounded Context must have a `[[CARD_ID]]` L1 anchor. If you can't find one in `step0_knowledge_anchors.md`, the context is either:
- Genuinely needed but Knowledge-uncovered → flag in `_unsupported_claims.md`
- A fabricated grouping with no domain reality → drop or merge

### Test 5 — Cross-context vocabulary clash
After drafting all contexts, scan glossaries (L1+). If the same word appears in 2 contexts with different meanings (e.g., `Subject` = "受試者" in Pretraining but "信件主旨" in Notification), explicitly rename in at least one — DDD requires disambiguation, not ambiguity.

## Naming conventions

**Prefer**: framework community vocabulary (per Step 2's primary framework).

- HuggingFace projects: `Pretraining Pipeline`, `Evaluation Harness`, `Hub Distribution`
- Django projects: `Subscription Lifecycle`, `Payment Integration`, `User Identity`
- FastAPI projects: `Order Management`, `Inventory`, `Notification`
- MNE-Python projects: `Signal Acquisition`, `Preprocessing`, `Statistical Analysis`

**Avoid**:
- Generic names: `Core`, `Common`, `Utils`, `Helpers` — these are the death of DDD
- Verb-y names: `ProcessUserData` is a function, not a context — use noun phrases
- LLM-fabricated names: `BrainSignalManager`, `IntelligentDecoder` — almost always fake. Use names that appear in the Knowledge cards.

## Common mistakes and fixes

| Mistake | Why it's wrong | Fix |
|---|---|---|
| Single big "Core" context with 80% of stories | "Core" hides the boundaries you need to identify | Split by noun-set; each noun cluster = one context |
| Context per Onion layer | Layers and contexts are orthogonal — layer is "where in code", context is "what concept" | Re-read Evans Ch. 14: bounded context crosses all 4 layers |
| Context per microservice (deployment-first) | DDD bounded context ≠ service boundary necessarily | Draw contexts from domain first; deployment can be informed later |
| Inventing context names not in Knowledge cards | LLM tends to coin slick names that don't match domain reality | Force every name to appear (or be derivable from) at least one `[[CARD_ID]]` |

## When NOT to draw contexts

If the project is genuinely L0 (≤ 5 stories, single domain), 2 contexts can become forced. In that case:
- 1 context is fine for ≤ 3 stories
- For 4-5 stories, prefer 2 contexts if there's any natural division (e.g., "produce a model" vs "evaluate a model"); else 1 is OK

Don't manufacture artificial boundaries to hit "2-7 contexts". Honesty beats theatre.
