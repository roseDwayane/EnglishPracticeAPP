---
name: pass_examples
description: 來自 20260510_eeg-to-language-decoding-sota 參考跑次的具體範例
---

# Pass Examples (Reference Run: 20260510)

Concrete examples from the bridge skill's reference run. Use these as calibration when the LLM is uncertain about borderline decisions.

---

## Pass 1 — Point selection calibration

### ✓ Included (clear-cut)

| Candidate | Why included |
|---|---|
| **DVI (Dataset Volume Index)** | Mentioned in Executive Summary + every theme + Cross-Theme Analysis; the session's central metric |
| **LaBraM** | Named in T4 Consensus + Methods + Key Results + step7 GAP_001 + canvas hub |
| **VEP Confound** | T1 Debates + Diverging Findings + step7 GAP_002 evidence |
| **Cross-Subject Complexity Trap** | T1 + Cross-Theme Converging Findings + step7 GAP_001 + step8 H1 motivation |

### ✗ Excluded (and why)

| Candidate | Excluded because |
|---|---|
| "EEGNet-Transformer" | Composite that uses two already-included Points; surfaces as a method instance in Plane T3 instead |
| "ZuCo dataset" | Dataset infrastructure — surfaces in Plane T1 §Methods, not its own P card |
| "Attention mechanism" | Generic ML concept — user's `20_Knowledge/10-Points/P01_Transformer.md` already covers it |
| "Mel-spectrogram regression" | Mentioned once in T3 Debates; single-paper terminology |

### Borderline (included with `low_confidence` tag)

| Candidate | Reasoning |
|---|---|
| "Phoneme-onset Masked Spectrogram Modeling" | New method introduced by the user's own proposed SAPL-EEG in step8 — not yet validated by anyone. Included because it's central to the session's Body, but tagged. |
| "Articulatory-trajectory mediation" | Anumanchipalli 2019's specific technique — appears in T5 only, but is a clean P card candidate |

---

## Pass 2 — Edge classification calibration

### Canvas edges from reference run (24 labeled edges):

#### Escalated to standalone cards

| Edge | Line type | Standalone card |
|---|---|---|
| `BrainBERT → DeWave (Transformer-for-neural-data lineage)` + `LaBraM → NeuroLM (same group, scaling)` + 5 more T4 edges | evolution | `E_draft_FoundationModel_Lineage.md` — combined because they're all part of one big T4 lineage; step6 spends ≥6 paragraphs on it |
| `JiangEtAl2024b → WangEtAl2025b (task-misalignment fix)` plus T4 Debates content | debate | `D_draft_Generic_vs_SpeechAligned_Pretraining.md` — central session debate |
| `ZhangEtAl2024 → DerakhsheshEtAl2025 (Chinese imagined-speech → cueless paradigm)` + T1 Debates + step7 GAP_002 | debate | `D_draft_Cued_vs_Cueless.md` |
| 4 edges in T5 + entire T5 Debates section | debate | `D_draft_Invasive_vs_NonInvasive.md` |

#### Kept as frontmatter patches

| Edge | Why patch only |
|---|---|
| `JiangEtAl2024a → WangEtAl2024a (shared: masked-EEG pretraining)` | Single sentence in T4 Consensus, no extended discussion — hierarchy relation, frontmatter only |
| `NietoEtAl2022 → MaEtAl2025 (BIDS standard adoption)` | Single canvas edge, no theme prose explanation — short causal, frontmatter |
| `NguyenEtAl2017 cites MartinEtAl2014` | Bibliographic only — frontmatter `source` field |

#### Unclassified (none in reference run)

The reference run had 0 unclassified edges because the user's canvas labels were uniformly descriptive. In a less-clean session, edges like `→` (no label) would land here.

---

## Pass 3 — Plane fill rate examples

| Plane | Q1 | Q2 | Q3 | Q4 | Q5 | Notes |
|---|---|---|---|---|---|---|
| F_draft_T1 | step6 T1 overview | 6 P cards | 1 standalone D + cross-references | T1 Dominant Methods | step7 GAP_002 quoted | Full |
| F_draft_T2 | T2 overview | 2 P cards (Riemannian, CSP) | NguyenEtAl→EinizadeEtAl (frontmatter patch listed) | T2 Dominant Methods | Inferred (no T2-specific GAP); cite SahaEtAl2019 inflection point | 5/5 |
| F_draft_T6 | T6 overview | 0 P cards (reviews don't usually become Points) | review evolution chain | PRISMA methodology | Reviews-misidentify-bottleneck pattern | 5/5, but member_points is empty (acceptable) |

**Takeaway**: A Plane with 0 member_points is acceptable when the theme's papers are themselves field-level reviews. Don't force-create P cards just to fill `member_points`.

---

## Pass 4 — Body Q-by-Q sourcing example

For `B_draft_eeg-to-language-decoding-sota`:

| Q | Filled from |
|---|---|
| Q1 | step8 §"Selected Gap Summary" + §"Executive Summary" first sentence |
| Q2 | step8 §"Scope IN" table + §"Conceptual Framework" pipeline boxes |
| Q3 | step8 §"Timeframe" (12 months: 2+4+3+3) — turned into Phase 1–4 with milestones M1–M4 |
| Q4 | step9 §"Contributions" 4 items → mapped to 4 Phase outputs |
| Q5 | step8 §"Risk Assessment" — each risk became a cross-phase impact arrow |
| Q6 | step8 Risk Assessment Mitigation column + step9 §"Approach" success criteria (4 pp BLEU-1 threshold) |
| Q7 | step9 §"Context and Motivation" first paragraph + step8 §journal_recommendations audience |

The reference Body has a Phase 5 "後續延伸" added — this was inferred from the user's step8 OUT scope (GAP_002, GAP_003 explicitly punted to future). Adding it makes the Body usable as long-term roadmap, not just a paper plan.

---

## Dedup report calibration

Reference run found **6 high-confidence matches** against user's existing 154 P cards:

| Draft | Matches | Levenshtein ratio |
|---|---|---|
| P_draft_LaBraM | P135_LaBraM | 1.00 |
| P_draft_NeuroLM | P144_NeuroLM | 1.00 |
| P_draft_BrainBERT | P119_BrainBERT | 1.00 |
| P_draft_CBraMod | P123_CBraMod | 1.00 |
| P_draft_EEGNet | P130_EEGNet | 1.00 |
| P_draft_NeuroTTT | P145_NeuroTTT | 1.00 |

All exact matches in this case. Future runs will have fuzzier cases — that's why the 0.85 threshold exists.

**16 NEW cards** had no match — these include the session's most distinctive contributions (DVI, Cross-Subject Complexity Trap, VEP Confound, SAPL-EEG proposal).

---

## What this run taught the skill design

(Notes for future maintenance, also written into the reference run's `_MANIFEST.md`):

1. **Pass 1 candidate threshold "≥2 mentions"** was tight enough to exclude 50+ T3 architecture variants while keeping the 22 important ones.
2. **Frontmatter patches** vastly outnumber standalone Line cards (12 vs 4) — confirming the default-to-patch policy is right.
3. **Plane Q5 must be source-bound** — when we let the LLM "infer common errors" once during prototyping, it invented plausible-sounding but unsupported claims. Now strictly tied to step7 GAPs / step6 Debates.
4. **Body card needs both step8 + step9** — step8 alone gives scope/risk but not motivation; step9 intro gives motivation but not risk. Both are required.
5. **SAPL-EEG-class proposal cards** are session outputs (the user's own proposed methods) — these are different from literature P cards. Tag `claim_type: methodological` + add note in `_DEDUP_REPORT.md` "consider promoting to `40-Body/` not `10-Points/`".
