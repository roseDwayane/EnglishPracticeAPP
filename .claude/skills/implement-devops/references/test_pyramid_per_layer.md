# Test Pyramid per Onion Layer

The detailed playbook for designing tests by Onion layer. Load this in Phase A.

## The shape: pyramid by Onion layer, not by test class

Traditional test pyramids talk about "unit / integration / e2e" by counts. The Onion-aware pyramid is more useful: each layer has its own appropriate test type, and you adjust mocking + speed targets accordingly.

```
        ▲
       / \   Framework / Drivers — smoke only (slow, real env)
      /   \
     /─────\
    /       \  Adapter — integration with real DB / fake server
   /─────────\
  /           \  Application — use case orchestration with mocked ABCs
 /─────────────\
/Domain          \  pure unit, zero mocks, milliseconds
─────────────────
```

The pyramid is wider at Domain because that's where most behavior lives at L1+; if your Adapter layer has more tests than Domain, you've inverted Onion and your tests are slow + fragile.

## Layer 1 — Domain (pure unit)

**Goal**: validate domain rules and pure math in milliseconds with zero external dependencies.

**Test type**: pure unit tests against pure functions / dataclass methods / aggregate root invariants.

**Mock policy**: ZERO mocks. If you need a mock to test Domain, the code under test is not in the Domain layer.

**Speed target**:
- Single test: < 10 ms
- Full Domain suite: < 5 秒
- If suite > 30 秒 → red flag, refactor

**Coverage target**:
- L0: ≥ 80%
- L1: ≥ 90%
- L2: ≥ 90% per Bounded Context

**Tools by language**:
- Python: pytest（pure functions, dataclass assertions, hypothesis for property-based testing）
- TypeScript: Vitest（faster than Jest for pure logic）
- Java: JUnit 5
- Rust: built-in cargo test

**Smell tests**:
- ❌ `from unittest.mock import patch` inside a Domain test file → violation
- ❌ tests starting with `requests.get(...)` or DB queries → violation
- ❌ test setUp creating directories or temp files → violation; use in-memory dataclasses

## Layer 2 — Application (mocked ABCs)

**Goal**: validate that use case orchestrators correctly compose Domain operations through their abstract interfaces.

**Test type**: use case tests with `MagicMock` / fake implementations of the Application layer's ABCs (Repository, Gateway, Storage).

**Mock policy**: mock the Application layer's ABCs only. Do not mock concrete adapters (those tests belong in Layer 3).

**Speed target**:
- Single test: < 100 ms
- Full Application suite: < 30 秒

**Coverage target**:
- L0: ≥ 70%
- L1: ≥ 80%
- L2: ≥ 80%

**Tools**:
- Python: pytest + unittest.mock + factory_boy（for fixture creation）
- TypeScript: Vitest + vi.mock
- Java: JUnit + Mockito

**Worked example pattern**:
```python
def test_pretrain_pipeline_invokes_corpus_unification(mocker):
    fake_corpus_repo = mocker.MagicMock(spec=AbstractCorpusRepo)
    fake_corpus_repo.list_active.return_value = [...]
    pipeline = PretrainPipeline(corpus_repo=fake_corpus_repo)
    pipeline.run(config=...)
    fake_corpus_repo.list_active.assert_called_once()
```

## Layer 3 — Adapter (integration)

**Goal**: validate that concrete adapters correctly bridge the Application's ABCs to real external systems.

**Test type**: integration tests with real or near-real external systems via test containers / sandbox APIs / fake servers.

**Mock policy**: mock at the network / process boundary only. The adapter itself runs full code path against a sandbox.

**Speed target**:
- Single test: < 10 秒
- Full Adapter suite: < 5 分鐘

**Coverage target**:
- L0: ≥ 40%（spot-check, not exhaustive）
- L1: ≥ 60%
- L2: ≥ 70% per Bounded Context

**Tools**:
- Python: pytest + testcontainers (docker-compose-based real DBs)
- Cross-language: Pact for consumer-driven contract testing
- Specific:
  - Database: testcontainers-postgres / testcontainers-mysql
  - HTTP API: responses (Python) / nock (Node) / WireMock (JVM)
  - Stripe: stripe-mock or Stripe's official sandbox
  - AWS: localstack

## Layer 4 — Framework / Drivers (smoke)

**Goal**: validate that the assembled application boots up + key flows complete end-to-end in a production-like environment.

**Test type**: smoke tests + selected e2e tests on a real or near-production environment.

**Mock policy**: minimal; near-real environment.

**Speed target**:
- Single test: ≤ 1 分鐘
- Full smoke suite: < 10 分鐘
- These often run as separate CI job (don't block PR merges)

**Coverage target**:
- L0: optional
- L1: ≥ 30% of critical paths
- L2: ≥ 50% of critical paths + per-region smoke

**Tools**:
- Python: pytest + playwright (for web) / locust (for API load)
- Cross-language: Cypress (web), k6 (HTTP load), pytest-bdd (BDD scenarios)

## Composition: what runs when

| Trigger | Layer 1 | Layer 2 | Layer 3 | Layer 4 |
|---------|---------|---------|---------|---------|
| Pre-commit hook (local) | ✅ | ✅ (subset) | ❌ | ❌ |
| PR push to feature branch | ✅ | ✅ | ✅ (subset) | ❌ |
| PR merge to main | ✅ | ✅ | ✅ | ✅ (smoke) |
| Nightly | ✅ | ✅ | ✅ | ✅ (full + load) |
| Pre-release | ✅ | ✅ | ✅ | ✅ + chaos engineering (L2) |

## When the layer-aware pyramid does NOT apply

- **Tiny scripts (< 200 LOC)**: just write integration tests directly; no value in layering
- **Notebooks for research analysis**: visual inspection is fine; no formal pyramid needed
- **Throwaway prototypes**: skip if lifespan < 1 month

For SCHOLAR-scale satellites (multi-month research projects), the pyramid is appropriate.
