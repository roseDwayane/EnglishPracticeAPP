# Framework Signals — Baseline keyword → Framework mapping

This file is the **baseline** table that maps technology keywords (extracted from the project's Step 0 + Step 1 artifacts) to candidate frameworks for the Framework Survey (Phase A).

**Override mechanism**: satellite teams can shadow this file with `framework_signals.local.md` in the same directory. The skill reads the local version first if it exists. Don't edit this baseline unless you're shipping changes upstream to SCHOLAR — the whole point of the override is to keep the baseline clean.

## How to use

1. Extract 1-3 keywords from the project's 系統架構維度 paragraph + user stories
2. Match keywords against the **Keyword** column below (substring match is fine)
3. Collect the corresponding **Candidate Frameworks** lists
4. Dedupe + run WebSearch verification per `framework_search_protocol.md`

If a keyword has no match in this table:
- Check `framework_signals.local.md` (satellite override)
- If still no match → fallback path (Phase A6 in SKILL.md)

## The table

| Keyword (or substring) | Candidate Frameworks |
|---|---|
| LLM / transformer / foundation model / fine-tune / embedding | HuggingFace `transformers`, PyTorch, LangChain, vLLM, llama.cpp |
| EEG / fMRI / MEG / neural signal / BCI / brain | MNE-Python, Braindecode, PyTorch, MOABB, EEGLAB (MATLAB), pyEDFlib |
| 前端 / 後端 / REST API / web / 網站 / SaaS | Django, Flask, FastAPI, Next.js, Nuxt, Express.js |
| computer vision / image / object detection / segmentation | PyTorch + torchvision, timm, Detectron2, MMDetection, Ultralytics YOLO |
| data pipeline / ETL / stream / 資料工程 | Airflow, Prefect, Dagster, Apache Beam, Pandas, Polars, Dask |
| real-time / inference / streaming serve | Ray Serve, BentoML, NVIDIA Triton, FastAPI + uvicorn, Modal |
| RL / reinforcement learning | Stable-Baselines3, RLlib, CleanRL, Gymnasium |
| time series / forecasting | sktime, Prophet, Darts, GluonTS, Nixtla |
| graph / GNN / network | PyTorch Geometric, DGL, NetworkX, igraph |
| audio / speech / ASR / TTS | torchaudio, ESPnet, SpeechBrain, Whisper, NeMo |
| tabular / classical ML / scikit | scikit-learn, XGBoost, LightGBM, CatBoost, pycaret |
| mobile / iOS / Android / Flutter / React Native | Flutter, React Native, SwiftUI, Jetpack Compose |
| desktop GUI / TUI | Electron, Tauri, PyQt6, Textual, Slint |
| database / ORM / SQL | SQLAlchemy, Prisma, TypeORM, Django ORM, Tortoise ORM |
| cache / queue / pub-sub | Redis, RabbitMQ, NATS, Kafka, Celery |
| auth / OAuth / SSO | Auth0, Clerk, Keycloak, Supabase Auth, NextAuth.js |
| testing / e2e / unit / integration | pytest, Vitest, Playwright, Cypress, Jest |
| CI / DevOps / deployment | GitHub Actions, GitLab CI, Argo CD, Flux, Earthly |
| infra-as-code / cloud / k8s | Terraform, Pulumi, Helm, Crossplane |
| monitoring / observability / tracing | Prometheus, Grafana, OpenTelemetry, Sentry, Datadog |

## Conventions

- **Order within a row matters slightly**: leftmost = most common starting point, rightmost = niche/specialized
- A project can match multiple rows — that's fine, just dedupe before running WebSearch
- Don't add a row unless you've seen it appear in 2+ real projects; otherwise it's noise

## When to extend

Add a new row when:
- A new technology domain appears in real satellite projects 2+ times
- An existing row's candidates are all stale (no recent commits) — replace them

Don't add a row for:
- A single satellite's preferred stack (use `framework_signals.local.md` instead)
- Hypothetical future technologies
- Library variants of an already-listed framework (e.g., don't add `transformers` AND `transformers-extras`)
