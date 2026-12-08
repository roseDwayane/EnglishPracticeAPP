---
session_id: "20260525_sapl-eeg-foundation-model"
step: 0
step_name: "decompose"
pipeline: "/implement"
upstream_hypothesis: "10_Research/20260510_eeg-to-language-decoding-sota/step8_hypothesis_specification.md"
knowledge_anchor: "20_Knowledge/40-Body/B04_LEM_system.md"
date: 2026-05-25
status: awaiting_CP1_approval
---

# Step 0 — Requirement Analysis Decomposition / 需求拆解

> **Pipeline:** `/implement` (Requirement Analysis pipeline, Step 0 of 7)
> **Upstream:** Research session `20260510_eeg-to-language-decoding-sota` (Step 8 hypothesis: SAPL-EEG)
> **Knowledge anchor:** `20_Knowledge/40-Body/B04_LEM_system.md`
> **Next gate:** **CP1 — Decomposition + Seeds approval**, gates Step 1 (User Stories)

---

## 1. Hypothesis Recap / 假說回顧

**H1 (Primary):** SAPL-EEG (Speech-Aligned Population-scale EEG-Language model) — a ~150M-parameter Transformer foundation model jointly pretrained on a 1.5M-sample multi-corpus union (Chisco + 3M-CPSEED + Thinking-Out-Loud + ChineseEEG + KARA-ONE + ArEEG) via three simultaneous objectives:

1. **L_mask** — phoneme-onset-aligned masked spectrogram modeling
2. **L_subj-adv** — subject-adversarial domain-invariant loss (gradient-reversal layer)
3. **L_text-CL** — EEG-text CLIP-style contrastive alignment against a frozen multilingual text encoder

…will **exceed the best of {LaBraM-FT, NeuroLM-FT, CBraMod-FT, DeWave, EEG2TEXT}** on cross-subject open-vocabulary BLEU-1 (Chisco / Thinking-Out-Loud / 3M-CPSEED held-out 10% subjects) **by ≥ 4 percentage points**.

**Secondary (H2):** Leave-one-objective-out ablation — subject-adversarial removal causes the largest drop (≥ 2 pp BLEU-1).
**Secondary (H3):** Generic-EEG generalization holds — equivalence (±2 pp TOST) vs LaBraM/CBraMod on BCI-IV-2a and TUH abnormal.

**Scope envelope (from Step 8):** 12 months, 4×H100 GPU node, 6 public corpora (~350 subjects, 4 languages), 3 pretraining runs (~700 H100-hours each), public-data only.

---

## 2. Knowledge Anchor — `B04_LEM_system.md` / 知識錨點

The user-selected anchor is **B04 (Body)**: the LEM 3D operational system MOC. SAPL-EEG is **a concrete instantiation of B04**, not a new theory. The anchor binds the engineering work to a pre-existing 7-module decomposition that already encodes domain semantics. We do **not** re-invent module boundaries — we inherit them.

### 2.1 Anchored modules (from B04 §2)

| B04 Module | B04 Name | SAPL-EEG touches? | Concrete touch-point |
|------------|----------|-------------------|---------------------|
| **A** | Pretraining Data Engineering | **YES** | 1.5M-sample union; 64ch resample @ 256 Hz; ICA; phoneme-onset forced alignment via G2P + Whisper-Forced-Aligner |
| B | Neural Tokenizer | NO (deliberate) | SAPL-EEG runs Theme-1/2 line (raw-MAE on spectrograms); no VQ codebook. This is a **design commitment**, not an omission. |
| **C** | Pretraining Objective | **YES (centre of mass)** | Three joint objectives (L_mask + L_subj-adv + L_text-CL). Direct attack on B04's feedback line #4 (C ↔ B) by *choosing* the no-tokenizer path. |
| **D** | Channel Flexibility | **YES** | Variable-channel adapters; multi-corpus → multi-montage; criss-cross attention from CBraMod |
| **E** | Post-Pretraining Deployment | **YES** | Held-out subject fine-tuning; downstream tasks (BLEU, 39-class semantic, retrieval rank) |
| **F** | Evaluation & Benchmarking | **YES** | Cross-subject BLEU; ablation matrix; cross-task generalization (BCI-IV-2a, TUH abnormal); permutation + Bonferroni |
| **G** | Backbone Architecture | YES (passive) | "Deliberately conservative" — criss-cross attention + rotary embeddings, no new SSM contribution. Module G is *inherited*, not engineered. |

### 2.2 Anchored broken feedback loops (from B04 §6)

SAPL-EEG is positioned as a **partial repair** of three of B04's seven diagnosed broken feedback loops:

| Loop | B04 diagnosis | SAPL-EEG repair |
|------|---------------|-----------------|
| **#1 F → C** (evaluation → pretraining recipe) | Broken (= Knowledge-scope GAP_001 in B04, ≠ Research-scope GAP_001) | SAPL-EEG runs an explicit **ablation matrix** on three pretraining objectives; results re-write the pretraining recipe. |
| **#3 E → A/C** (deployment → pretraining) | New-born but still broken (PRISM/NeuroTTT only patch downstream) | Cross-subject failure mode is **encoded into pretraining** via L_subj-adv, not patched at test-time. |
| **#5 F → D** (evaluation → channel strategy) | Broken (= B04 GAP_002) | SAPL-EEG does not directly close this, but its variable-channel adapter is the substrate on which a follow-up GAP_002 study could run. |

### 2.3 Cross-domain import rows applied (from B04 §7b.2)

| B04 row | Imported module | SAPL-EEG instantiation |
|---------|-----------------|------------------------|
| #1 (LEM scaling law) | LLM Chinchilla / IsoFLOP | Out of scope for SAPL-EEG (deferred to GAP_001 follow-up); SAPL-EEG runs at one budget point. |
| #4 (channel flexibility) | LVM register tokens | Considered for variable-channel adapter (optional); will reach Step 1 user-story discussion. |
| #5 (subject variance) | LSM speaker adaptation + LVM test-time training | **Directly imported** as L_subj-adv (GRL) — the core methodological novelty of SAPL-EEG. |

**Rule applied:** B04 §7b.5 Rule 4 ("EEG specialisation must be preserved") — Plane D (channel flexibility) and Plane E (subject adaptation) are kept EEG-native; we do **not** copy LLM speaker-adaptation wholesale.

---

## 3. Three-Dimensional Decomposition / 三維拆解

Each row below is a requirement fragment placed at the intersection of {Functional, Architecture, Process}.

### 3.1 Functional dimension — what the system DOES

| F-id | Capability | Inherits B04 module | Source clause in hypothesis |
|------|-----------|---------------------|----------------------------|
| F1 | Ingest 6 public EEG corpora and produce a unified 64-ch / 256 Hz / phoneme-aligned tensor stream | A | IN-scope Population; Risk row 1 |
| F2 | Pretrain a ~150M Transformer encoder with three joint losses to convergence | C, G | RQ1; H1 antecedent |
| F3 | Fine-tune the pretrained encoder on held-out subjects of 3 target corpora | E | RQ2; H1 |
| F4 | Emit predictions for 5 downstream tasks (open-vocab text, 39-class semantic, retrieval rank, BCI-IV-2a, TUH abnormal) | E, F | Secondary outcomes (a)–(e) |
| F5 | Run leave-one-objective-out ablation and report per-objective contribution | F | RQ3; H2 |
| F6 | Run pre-registered statistical tests (permutation + Bonferroni; ANOVA; TOST) and produce a single results table | F | All three hypotheses |
| F7 | Publish the SAPL-EEG checkpoint + 1.5M-sample phoneme alignments as a reusable artifact | (cross-domain rule 1, reverse) | Contribution (2) in Executive Summary |

### 3.2 Architecture dimension — how the system is STRUCTURED

| A-id | Concern | Inherits B04 module | Notes |
|------|---------|---------------------|-------|
| A1 | Data layer: multi-corpus loader, standardiser, forced-alignment pipeline | A | Anchored to B04 Module A; needs a forced-alignment sub-component (G2P + Whisper-Forced-Aligner) |
| A2 | Representation layer: Transformer encoder with rotary PE + criss-cross attention + variable-channel adapters | G, D | Backbone deliberately conservative (B04 §227, EN paragraph after `└── L_total`) |
| A3 | Objective layer: three loss heads + weighted sum + GRL scheduler | C | The novelty surface; carries the C ↔ G interlock (B04 §3 dependency rule "G ↔ C") |
| A4 | Adaptation layer: fine-tuning head + per-task decoder (text head, classifier head, retrieval head) | E | Decouples pretraining encoder from task-specific output for fair multi-task evaluation |
| A5 | Evaluation harness: metric calculators, statistical tests, ablation orchestrator | F | Anchored to B04 Module F; this is where feedback loop #1 (F→C) is operationalized |
| A6 | Artifact layer: checkpoint storage, alignment-annotation export, results table generator | F, A | Closes the contribution loop back to the community |
| A7 | Compute layer: 4×H100 distributed training, gradient checkpointing, FlashAttention-3 | (engineering substrate) | Cross-cut concern; required by Risk row 3 (compute budget overrun) |

### 3.3 Process dimension — how the system is BUILT

| P-id | Phase | Cadence | Anchored DoD signal |
|------|-------|---------|--------------------|
| P1 | Data preparation (2 months) | One-shot; preprocessing pipeline frozen at month-2 | Risk row 1 mitigation: 200-sample hand-check of forced alignment |
| P2 | Pretraining runs (4 months, 3 runs × ~700 H100-h) | 3 discrete runs; each run has a debug → main → ablation cadence | RQ1 success: per-objective loss oscillation < 10% over final 20% of training; joint val-loss plateau within ≤ 3000 H100-h |
| P3 | Fine-tuning + downstream evaluation (3 months) | Per-corpus held-out splits; subject-level (not trial-level) | Cross-subject BLEU-1 reported with 95% bootstrap CI per corpus, meta-analysed via inverse-variance weighting |
| P4 | Ablation matrix (parallel with P3 latter half) | 3 ablation conditions × 3 corpora; run as a sweep on the same compute pool | H2 ANOVA partial η² reported per ablation |
| P5 | Generalization check (1 month overlap with P3) | BCI-IV-2a + TUH abnormal | H3 TOST equivalence (±2 pp) per benchmark |
| P6 | Writing / revision (3 months) | NeurIPS / ICLR / Nature MI submission cycle | Pre-registered negative-result framing on OSF before P2 main run (Risk row 5 mitigation) |
| P7 | Iteration cadence | Monthly internal review against B04 §6 feedback loops #1/#3/#5 | At each monthly checkpoint, ask: "Has any decision broken a feedback line we promised to repair?" |

---

## 4. Three 2D Intuitive Seeds / 三張 2D 直覺種子

Each seed projects two of the three dimensions onto a single design surface. Downstream sub-skills (Step 3 DDD / Step 5 DevOps / Step 6 Agile) will **refine** these seeds — they are deliberately under-specified here.

### 4.1 DDD Seed (Functional × Architecture) — "What × How structured"

```
                    Architecture →
                  ┌────────┬────────┬────────┬────────┬────────┬────────┬────────┐
                  │  A1    │  A2    │  A3    │  A4    │  A5    │  A6    │  A7    │
                  │ Data   │ Repr.  │ Object │ Adapt. │ Eval   │ Artif. │ Compute│
   Functional ↓   │ layer  │ layer  │ layer  │ layer  │ harness│ layer  │ layer  │
   ┌──────────────┼────────┼────────┼────────┼────────┼────────┼────────┼────────┤
   │ F1 Ingest    │   ●●   │        │        │        │        │   ●    │   ●    │
   │ F2 Pretrain  │   ●    │  ●●●   │  ●●●   │        │        │   ●    │  ●●●   │
   │ F3 Finetune  │        │   ●●   │        │  ●●●   │        │        │   ●    │
   │ F4 Predict   │        │   ●    │        │  ●●●   │   ●    │        │        │
   │ F5 Ablate    │        │   ●    │  ●●    │   ●    │  ●●●   │        │   ●    │
   │ F6 Statistics│        │        │        │        │  ●●●   │   ●    │        │
   │ F7 Publish   │   ●    │        │        │        │        │  ●●●   │        │
   └──────────────┴────────┴────────┴────────┴────────┴────────┴────────┴────────┘
   ● light coupling   ●● standard   ●●● core responsibility
```

**Provisional Bounded Contexts (sketch, to be refined by Step 3 implement-ddd):**

| BC sketch | Functional centre | Architecture centre | B04 module |
|-----------|------------------|---------------------|-----------|
| **BC_Corpus** | F1, F7 (annotation publish) | A1, A6 | A |
| **BC_Pretraining** | F2 | A2, A3, A7 | C, G |
| **BC_Adaptation** | F3, F4 | A4 | E |
| **BC_Evaluation** | F5, F6 | A5, A6 | F |

**Intuitive level guess:** **L1 Standard DDD** (one ubiquitous-language glossary per BC, aggregate roots named for `Corpus`, `PretrainingRun`, `AdaptedModel`, `EvaluationReport`). Not L0 (the cross-context coupling between pretraining and evaluation is non-trivial — feedback loop #1) and not L2 (we are not building a long-lived multi-team product; one paper, one release).

### 4.2 DevOps Seed (Architecture × Process) — "How structured × How built"

```
                    Process →
                  ┌────────┬────────┬────────┬────────┬────────┬────────┬────────┐
                  │  P1    │  P2    │  P3    │  P4    │  P5    │  P6    │  P7    │
                  │ Data   │ Pretra │ Fine-  │ Ablat. │ Generl │ Write  │ Iter.  │
   Arch.      ↓   │ prep   │ in     │ tune   │        │        │        │ cadence│
   ┌──────────────┼────────┼────────┼────────┼────────┼────────┼────────┼────────┤
   │ A1 Data      │  ●●●   │   ●    │   ●    │        │   ●    │        │   ●    │
   │ A2 Repr.     │        │  ●●●   │   ●●   │   ●    │   ●    │        │        │
   │ A3 Object    │        │  ●●●   │        │  ●●●   │        │        │   ●    │
   │ A4 Adapt.    │        │        │  ●●●   │   ●    │  ●●●   │        │        │
   │ A5 Eval      │        │   ●    │  ●●●   │  ●●●   │  ●●●   │   ●    │  ●●●   │
   │ A6 Artifact  │   ●    │   ●    │   ●    │   ●    │   ●    │  ●●●   │   ●    │
   │ A7 Compute   │   ●    │  ●●●   │   ●●   │   ●●   │   ●    │        │        │
   └──────────────┴────────┴────────┴────────┴────────┴────────┴────────┴────────┘
```

**Provisional Test Pyramid (sketch, to be refined by Step 5 implement-devops):**

```
                        ┌────────────────────────────┐
                        │ E2E: full P1→P5 dry run on │   (1 run per pretraining cycle)
                        │ a 10K-sample sub-corpus    │
                        └────────────────────────────┘
                  ┌────────────────────────────────────────┐
                  │ Integration: each BC boundary verified  │   (CI on every PR)
                  │  Corpus→Pretraining, Pretraining→      │
                  │  Adaptation, Adaptation→Evaluation     │
                  └────────────────────────────────────────┘
         ┌──────────────────────────────────────────────────────────┐
         │ Unit: loss-head math, GRL scheduler, metric calculators,  │   (pre-commit)
         │       statistical test functions, alignment-pipeline      │
         │       components, channel-adapter dimensions              │
         └──────────────────────────────────────────────────────────┘
```

**Provisional CI/CD cadence (sketch):**

- **Pre-commit:** unit tests on metric/loss/test functions (< 30 s)
- **Per-PR:** integration tests on a 1k-sample fixture corpus (< 10 min)
- **Per-pretraining-run kickoff:** smoke test on a 10K-sample sub-corpus going through the full P1→P5 pipeline (< 2 h on 1×A100)
- **Deployment strategy:** trunk-based + tagged release per checkpoint; no blue-green (this is a research artifact, not a service)
- **MTTR target:** mean time to repair a broken pretraining run ≤ 24 h (Risk row 3 alignment)

### 4.3 Agile Seed (Functional × Process) — "What × How built"

```
                    Process →
                  ┌────────┬────────┬────────┬────────┬────────┬────────┬────────┐
                  │  P1    │  P2    │  P3    │  P4    │  P5    │  P6    │  P7    │
                  │ Data   │ Pretra │ Fine-  │ Ablat. │ Generl │ Write  │ Iter.  │
   Funct.     ↓   │ prep   │ in     │ tune   │        │        │        │ cadence│
   ┌──────────────┼────────┼────────┼────────┼────────┼────────┼────────┼────────┤
   │ F1 Ingest    │  ●●●   │   ●    │        │        │        │        │        │
   │ F2 Pretrain  │   ●    │  ●●●   │        │        │        │        │   ●    │
   │ F3 Finetune  │        │        │  ●●●   │        │        │        │   ●    │
   │ F4 Predict   │        │        │  ●●    │   ●    │  ●●●   │        │        │
   │ F5 Ablate    │        │   ●    │   ●    │  ●●●   │        │        │   ●    │
   │ F6 Statistics│        │        │   ●●   │   ●●   │   ●●   │   ●    │   ●    │
   │ F7 Publish   │   ●    │        │        │        │        │  ●●●   │        │
   └──────────────┴────────┴────────┴────────┴────────┴────────┴────────┴────────┘
```

**Provisional sprint sketch (to be refined by Step 6 implement-agile):**

Given a 12-month envelope with monthly internal reviews, 6 sprints × ~2 months each:

| Sprint | Months | Primary User Stories (placeholders for Step 1) | Critical-path output |
|--------|--------|------------------------------------------------|---------------------|
| S1 | 1–2 | "Corpus engineer can ingest 6 datasets in unified format" | Frozen preprocessing pipeline |
| S2 | 3–4 | "Pretraining engineer can launch a 3-objective joint run" | First debug pretraining run completes |
| S3 | 5–6 | "Pretraining engineer can launch the main run within budget" | Main SAPL-EEG checkpoint |
| S4 | 7–8 | "Researcher can fine-tune the checkpoint per corpus and obtain BLEU" | H1 primary result |
| S5 | 9–10 | "Researcher can run the ablation matrix and the generalization check" | H2 + H3 results |
| S6 | 11–12 | "Author can produce a submission-ready manuscript bundle" | Paper draft + OSF preregistration delta |

**Iteration cadence sketch:** monthly review against B04 §6 feedback loops + risk register (Risk rows 1–5). If H1 underperforms by end of S4, S5 pivots to "negative-result + diagnosis" reframing (Risk row 5 mitigation, pre-registered on OSF).

---

## 5. Decomposition Quality Checks / 拆解品質檢查

| Check | Result |
|-------|--------|
| Each Functional row maps to ≥ 1 Architecture concern and ≥ 1 Process phase | ✅ verified in §4.1 + §4.3 matrices |
| Each Architecture concern has a B04 module anchor or an explicit "engineering substrate" tag | ✅ §3.2 col 3 |
| Each Process phase has a DoD signal traceable to the hypothesis or a risk-row mitigation | ✅ §3.3 col 4 |
| The three 2D seeds collectively cover all (F × A), (A × P), (F × P) pairs that appear in the matrices | ✅ §4.1 / §4.2 / §4.3 |
| No requirement fragment lives outside B04's 7 modules (or is justified as a substrate) | ✅ Only A7 (compute) lacks a B04 module — flagged as substrate |
| The C ↔ G interlock from B04 §3 is preserved in the architecture | ✅ A2 + A3 are coupled in the DDD seed (BC_Pretraining holds both) |
| Out-of-scope items from Step 8 §"OUT Scope" do not appear as Functional rows | ✅ no clinical, no cueless, no invasive, no real-time, no commercial comparison, no extra languages |

---

## 6. Open Questions Surfaced for CP1 / 留交 CP1 的開放問題

1. **A7 Compute — should it be a Bounded Context (BC_Infrastructure) or a cross-cut?** Current sketch treats it as cross-cut. Step 3 implement-ddd will need to decide; the L1 vs L2 evolution trigger depends on it.
2. **F7 Publish artifact — is the SAPL-EEG checkpoint a single aggregate, or a family (checkpoint + alignments + results-table)?** The DDD seed currently puts it under BC_Evaluation via A6, but Step 1 might re-locate it.
3. **Module B (Neural Tokenizer) is deliberately empty.** Should we record this as an explicit "Architectural decision: no VQ codebook" in Step 2 implement-architect? Recommended.
4. **Feedback loop #5 (F→D) is anchored but not repaired by SAPL-EEG.** Should Step 1 user stories include a "future-work hook" story? Recommended for traceability but not for execution.
5. **Pre-registration timing.** Risk row 5 says "pre-register negative-result framing on OSF before main run." Should this become an explicit User Story in Sprint S2 (before the main pretraining kicks off)? Recommended.

---

## 7. CP1 Review Material — What the Human Should Approve / CP1 待人類核准事項

> **🛑 Checkpoint 1: Decomposition + Seeds approval**
> Gates: Step 1 (User Stories)

### 7.1 Things to confirm

1. **Knowledge anchor is correct.** The user explicitly selected `B04_LEM_system.md` as the scope. Confirm B04 (not e.g. a Plane MOC or a Point card) is the right level of abstraction. ✅ recommended approve — B04 is a Body MOC which is the right granularity for "instantiate a foundation-model system."
2. **The 7-module mapping in §2.1 is faithful.** Specifically: SAPL-EEG touches A/C/D/E/F (active) and inherits G (passive) and deliberately omits B. Approve or correct.
3. **The 3 feedback loops in §2.2 are the right ones to claim.** We claim partial repair of #1 / #3 / partial-substrate for #5. We do **not** claim repair of #2 / #4 / #6 / #7 / #8. Approve the claim envelope.
4. **The cross-domain import rows in §2.3 are the right borrowings.** Specifically the import of LSM speaker-adaptation as L_subj-adv (B04 §7b.2 row 5). Approve.
5. **The 3D decomposition (§3) is well-formed.** No requirement fragment is dangling.
6. **The 2D seeds (§4) are reasonable starting points** for downstream Step 3 / Step 5 / Step 6 to refine. They are deliberately under-specified.
7. **The 5 open questions in §6** are flagged correctly and can be deferred to later steps.

### 7.2 Possible adjustments at this checkpoint

- **Tighten or widen the anchored-module set.** If the human wants SAPL-EEG to also explicitly engineer Module G (rather than inherit it conservatively), that is a major scope change and requires re-decomposition.
- **Add or drop a feedback loop claim.** If the human wants SAPL-EEG to actively repair feedback loop #2 (F → A data composition), add an explicit ablation on data-mix and re-run §3 / §4.
- **Reframe BC_Corpus and BC_Evaluation as a single BC.** Would lower the DDD level to L0 — only do this if the human explicitly wants a sketch-level treatment.
- **Re-budget the Process phases.** If the 12-month envelope is wrong, §3.3 and §4.3 need revision before Step 1.
- **Add a User Story hook for pre-registration** (per open question 5).

### 7.3 To proceed

Reply one of:
- **"CP1 approved — proceed to Step 1"** → triggers `implement-userstory` to refine the Agile seed §4.3 into INVEST-scored User Stories with BDD acceptance criteria.
- **"CP1 approved with adjustments: <list>"** → applies adjustments, then proceeds.
- **"CP1 rejected — re-decompose"** → returns to Step 0 with the cited issues.

---

## 8. Artifacts written this step / 本步驟產出檔案

| File | Purpose |
|------|---------|
| `step0_session_config.json` | Machine-readable session state (current_step, upstream pointers, anchor pointers, CP status) |
| `step0_requirement_decomposition.md` | This file — human review material for CP1 |

**Next step (after CP1 approval):** Step 1 `implement-userstory` — refine the Agile seed (§4.3) into User Stories with INVEST + BDD acceptance criteria. **Paused. Awaiting CP1.**
