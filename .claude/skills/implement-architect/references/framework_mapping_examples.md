# Framework Mapping Examples

Worked examples of mapping real frameworks to Onion's 4 layers. Use these as templates when you write the §Onion Mapping table in `step2_architecture_layers.md`.

The English commentary explains the choices; the table headers are the same 繁中 ones you'll use in actual outputs.

---

## Example 1 — HuggingFace + PyTorch (ML / LLM / EEG foundation model)

Primary framework: `transformers` (HuggingFace), with PyTorch as the underlying tensor library.

Native project structure (from HF cookiecutter): `models/`, `datasets/`, `trainers/`, `training_scripts/`, `evaluation/`.

| 洋蔥層 | HuggingFace+PyTorch 對應 | 範例 module 命名 |
|---|---|---|
| Entities / Domain | 模型 spec 純 dataclass (層數、維度、損失公式)；evaluation metric 純數學定義 | `domain/model_spec.py`, `domain/metrics.py` |
| Use Cases / Application | 訓練流程 orchestrator（含抽象 `DataLoader` / `Checkpointer` ABC）；評估管線 | `usecase/train_pipeline.py`, `usecase/eval_pipeline.py` |
| Interface Adapters | `Dataset` 子類（HF datasets `Dataset.from_*`）；wandb logger；S3 checkpoint storage；HF Hub uploader | `adapter/hf_dataset.py`, `adapter/wandb_logger.py`, `adapter/hf_hub.py` |
| Frameworks & Drivers | `nn.Module` 子類（實作 spec）；HF `Trainer`；CUDA backend；HF Tokenizer impl | `infra/torch/model_impl.py`, `infra/hf/trainer_wrapper.py` |

**Conflict — `nn.Module`**:
- Both Domain (defines architecture math) AND Framework (inherits from torch)
- Resolution: split into `domain/eeg_net_spec.py` (pure dataclass: layer dims, attention type) + `infra/torch/eeg_net_impl.py` (nn.Module that takes the spec)

**Conflict — `Trainer`**:
- Bundles use case orchestration + framework-specific training loop
- Resolution: wrap `Trainer` in your own `TrainPipeline` (Use Case) that calls into a thin Adapter; if you need to swap to `accelerate` or pure-PyTorch loop later, only the Adapter changes

**Conflict — HF Dataset**:
- HF `Dataset.from_csv` does I/O immediately upon construction
- Resolution: keep the HF call in Adapter; Domain works with simple `EEGSegment` dataclasses; the Adapter converts in/out

---

## Example 2 — Django (Web Backend)

Primary framework: Django + Django REST Framework (DRF) for API.

Native project structure: `<app>/models.py`, `<app>/views.py`, `<app>/serializers.py`, `<app>/services.py` (optional), `<app>/admin.py`.

| 洋蔥層 | Django 對應 | 範例 module 命名 |
|---|---|---|
| Entities / Domain | 純 dataclass 表示業務概念（Subscription state machine, Plan）；純業務規則 | `<app>/domain/subscription.py`, `<app>/domain/billing_rules.py` |
| Use Cases / Application | 業務 service：協調 Domain 規則與 Repo ABC | `<app>/services/change_plan.py`, `<app>/services/process_webhook.py` |
| Interface Adapters | `models.Model` 子類（ORM mapping）；DRF `Serializer`；`Repository` 實作；外部 API client（Stripe SDK） | `<app>/models.py`, `<app>/repos.py`, `<app>/serializers.py`, `<app>/external/stripe_client.py` |
| Frameworks & Drivers | `views.py` (DRF ViewSets)；`urls.py`；Django settings；Celery tasks；middleware | `<app>/views.py`, `<app>/celery_tasks.py` |

**Conflict — `models.Model`**:
- Same as Onion guide's worked example: Django Model is ORM Adapter, not Entity
- Resolution: when you need pure business logic, define a `domain/subscription.py` dataclass; Model has `from_domain` / `to_domain` methods

**Conflict — DRF Serializer**:
- Bridges HTTP (Framework) and Model (Adapter), feels middle-layer
- Resolution: classify as Adapter; if you need pure validation logic, put it in Domain

---

## Example 3 — FastAPI + SQLAlchemy (modern Python API)

Primary framework: FastAPI for HTTP, SQLAlchemy 2.0 for DB.

Native project structure (community consensus): `api/`, `domain/`, `services/`, `repositories/`, `infrastructure/`.

| 洋蔥層 | FastAPI+SQLAlchemy 對應 | 範例 module 命名 |
|---|---|---|
| Entities / Domain | Pydantic dataclass 表示 entity；業務規則；domain exceptions | `domain/order.py`, `domain/exceptions.py` |
| Use Cases / Application | service 層；Repo ABC | `services/place_order.py`, `services/abstract_repo.py` |
| Interface Adapters | SQLAlchemy `Mapper`；Repo 實作；Pydantic request/response schemas（HTTP boundary） | `infrastructure/orm/models.py`, `infrastructure/orm/sql_repo.py`, `api/schemas.py` |
| Frameworks & Drivers | FastAPI `@app.get(...)` routes；middleware；deps injector | `api/routes.py`, `api/dependencies.py` |

This stack maps cleanly to Onion — fewer conflicts than Django because FastAPI doesn't bundle ORM.

---

## Example 4 — MNE-Python (EEG signal processing)

Primary framework: MNE-Python for EEG I/O + preprocessing.

Native project structure: scripts/notebooks-heavy; no canonical cookiecutter. Most projects organize by analysis pipeline stage.

| 洋蔥層 | MNE-Python 對應 | 範例 module 命名 |
|---|---|---|
| Entities / Domain | 純 dataclass 表示 trial/segment metadata；evaluation metric 定義；signal-processing math （不依賴 mne） | `domain/trial.py`, `domain/metrics.py` |
| Use Cases / Application | 分析流程 orchestrator（含抽象 `RawLoader` / `ResultStore`） | `usecase/erp_analysis.py`, `usecase/connectivity_pipeline.py` |
| Interface Adapters | `mne.io.read_raw_*` wrappers；MNE Epochs ↔ Domain Trial converter；HDF5 storage | `adapter/mne_loader.py`, `adapter/h5_storage.py` |
| Frameworks & Drivers | matplotlib/MNE viz；scipy stats wrappers；BIDS layout impl | `infra/viz/topomaps.py`, `infra/bids/layout.py` |

**Conflict — MNE Epochs**:
- Bundles signal data + metadata + accessor methods
- Resolution: Adapter wraps Epochs; Domain operates on simpler `Trial` dataclasses; converter pulls just the channels/times needed

---

## Example 5 — Next.js (modern frontend)

Primary framework: Next.js 14+ App Router.

Native project structure: `app/`, `components/`, `lib/`, `services/` (server actions).

| 洋蔥層 | Next.js 對應 | 範例 module 命名 |
|---|---|---|
| Entities / Domain | TypeScript types/interfaces for business entities；pure utility functions | `lib/domain/order.ts`, `lib/domain/pricing.ts` |
| Use Cases / Application | server actions；client-side business logic hooks | `services/place-order.ts`, `hooks/use-order-state.ts` |
| Interface Adapters | API route handlers；fetchers (server-side)；data validators (zod schemas) | `app/api/orders/route.ts`, `lib/api/order-client.ts` |
| Frameworks & Drivers | Next.js page/layout components；CSS frameworks；third-party UI kits | `app/orders/page.tsx`, `components/ui/button.tsx` |

**Conflict — Server Components vs Client Components**:
- Server Components can directly call services (Use Cases) — feels like crossing layers
- Resolution: it's fine; the layer distinction is logical, not network-physical. Server Components are Frameworks that happen to bridge directly to Use Cases without an API in between.

---

## Patterns you can lift

Across all 5 examples:

1. **Pure dataclass / Pydantic model in Domain, framework-specific impl elsewhere** — this resolves the most common conflict (PyTorch nn.Module, Django Model, MNE Epochs)
2. **ABC defines the seam between Application and Adapter** — concrete impls live in Adapter, Use Cases depend on the ABC only
3. **Adapters can use framework SDKs** — `boto3`, `stripe`, `mne.io.read_raw_*`, HF `Dataset.from_csv` all belong here
4. **Frameworks & Drivers is the "outermost ring" + glue** — never inverted dependency

When you write your project's §Onion Mapping table, use the framework column header that matches your primary framework (e.g., "HuggingFace+PyTorch 對應" not "Onion 對應").
