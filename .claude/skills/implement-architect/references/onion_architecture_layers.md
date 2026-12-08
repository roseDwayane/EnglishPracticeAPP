# Onion / Clean Architecture — The 4 Canonical Layers

Quick reference for what belongs in each layer. Load this when you're unsure where a concern goes.

## The 4 layers, inside-out

### Layer 1 — Entities / Domain

**What lives here**: pure data structures + pure algorithms.

Concrete examples:
- Value objects: `EEGSegment`, `Money`, `Address`, `PhonemeSequence`
- Domain rules: "a subscription cannot be active and canceled simultaneously"
- Pure math: signal processing equations, loss function definitions (as math, not as `nn.Module`)
- Domain exceptions: `InvalidPhonemeAlignmentError`

**Rules**:
- Can import: Python stdlib, numpy, pure-math libraries with no I/O
- Cannot import: torch, tensorflow, requests, Django, SQLAlchemy, any framework, any I/O
- Should be testable in milliseconds with zero mocks

### Layer 2 — Use Cases / Application

**What lives here**: orchestrators of domain operations + interface definitions.

Concrete examples:
- `TrainPipeline` (uses Domain models + abstract `DataSource` interface)
- `SubscriptionChangePlanUseCase` (uses Domain rules + abstract `PaymentGateway` interface)
- `EvaluateCheckpointUseCase` (uses Domain metrics + abstract `CheckpointStorage` interface)
- Abstract Base Classes (ABCs) / Protocols that the next layer must implement

**Rules**:
- Can import: Domain, abstract interfaces
- Cannot import: concrete adapters, frameworks
- Tests use fakes/mocks of the abstract interfaces

### Layer 3 — Interface Adapters

**What lives here**: concrete implementations of Application Layer's interfaces.

Concrete examples:
- `PostgresUserRepo` (implements `UserRepo` ABC defined in Application)
- `StripePaymentGateway` (implements `PaymentGateway`)
- `WandbCheckpointStorage` (implements `CheckpointStorage`)
- `EEGCorpusS3DataSource` (implements `DataSource`)
- REST API serializers / deserializers
- CLI argument parsers

**Rules**:
- Can import: Application interfaces, Domain models (for type hints), specific frameworks (boto3, requests, psycopg2)
- Tests require mocked external systems or integration tests

### Layer 4 — Frameworks & Drivers

**What lives here**: actual framework code.

Concrete examples:
- `torch.nn.Module` subclass bodies
- Django `Model` / `View` classes
- FastAPI `@app.get(...)` decorated functions
- Pure framework configuration files (`celeryconfig.py`)
- Database drivers, GPU drivers

**Rules**:
- Can import anything
- Tests are usually smoke tests / config validation

## The Dependency Rule

The dependency arrow points **inward only**: outer layers depend on inner; **never the reverse**.

In Python terms: a Domain module's `import` lines should ONLY pull from stdlib + Domain. A Use Case module imports Domain + its own ABCs. Adapters import Use Cases (to know which ABC they implement) + their framework. Frameworks & Drivers can import whatever, but downstream code shouldn't reach in.

## Layer boundary smell tests

If you find yourself writing:

| Smell | Likely violation | Fix |
|---|---|---|
| `from torch import nn` inside `domain/...` | Domain importing Framework | Split: Domain has the spec dataclass, Framework has the impl |
| `from django.db import models` inside `usecase/...` | Use Case importing Framework | Define an abstract Repo interface; concrete impl moves to Adapter |
| `from infra.s3 import bucket` inside `domain/...` | Domain importing Adapter | Same: define abstract DataSource, push impl outward |
| Mock count > 5 in a single Domain unit test | Domain too coupled to externals | Refactor: move the externally-coupled logic into Use Case or Adapter |

## Worked example: where does PyTorch's nn.Module live?

This is the most common confusion in ML projects.

A PyTorch model serves two roles:
1. **Domain**: it defines the model's *architecture* — a mathematical spec
2. **Framework**: it inherits from `torch.nn.Module` to actually execute

**Resolution**: split into two artifacts.

- `domain/eeg_net_spec.py` — a pure dataclass describing layers, dimensions, hyperparameters. No torch.
- `infra/torch/eeg_net_impl.py` — the actual `nn.Module` subclass, takes the spec as input.

Now Domain tests can verify "spec dataclass roundtrips through YAML" without GPU; Framework tests verify "impl produces correct output shapes" with PyTorch but not domain logic.

## Worked example: where does Django's Model live?

Django's `models.Model` is even more entangled — it IS the entity AND the ORM mapping.

**Resolution** (Django-pragmatic, not Onion-purist):
- Treat `models.Model` subclasses as Adapter-layer artifacts (they're ORM-coupled)
- Define a separate Domain dataclass when you need pure business logic (e.g., `Subscription` dataclass for state-machine reasoning)
- Adapters bridge: a Django model and a Domain dataclass can convert via `from_orm_model` / `to_orm_model` methods

This isn't "perfect" Onion but is sustainable; trying to fully separate them in Django creates more pain than it solves.

## When to deliberately violate Onion

Some projects (small CLI tools, throwaway scripts, single-file notebooks) don't need 4 layers. **Onion exists to manage complexity**; if you have none, don't impose layers.

A reasonable threshold: if your codebase has < 1000 LOC AND only one developer, skip the layers, ship the script. Revisit when you cross 2000 LOC or add a second dev.

For SCHOLAR-scale satellites (multi-month research projects with eventual reproducibility requirements), Onion is appropriate — the cost of mis-layering shows up months later when the model trains differently on a teammate's machine.
