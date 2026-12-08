# Example Human Review Inputs

This file shows realistic examples of all three input formats accepted by `scripts/ingest_human_review.py`. Each format produces the same canonical flag schema; pick whichever matches the form your reviewer naturally produces.

The script auto-detects the format from the file's first non-empty character (`[`/`{` → JSON, `#` → markdown, otherwise → free text). You can override with `--format json|markdown|freetext`.

---

## Format A — Pre-structured JSON (most reliable)

Save as `human_review_input.json`. Use when the reviewer (or you, transcribing) can produce structured data directly.

```json
[
  {
    "file": "04_results.tex",
    "line": 88,
    "quote": "achieves 99.99\\% accuracy on the held-out test set",
    "type": "HUMAN_NUMBER_FEEDBACK",
    "severity": "critical",
    "instruction": "Replace 99.99 with 99.97 — Table 3 row 4 reports 99.97% on the held-out subjects, 99.99% appears nowhere in the source data.",
    "evidence_expected": "99.97% per Table 3 row 4"
  },
  {
    "file": "01_introduction.tex",
    "section": "§1.3",
    "quote": "first study to combine EEG with eye-gaze",
    "type": "HUMAN_OVERCLAIM",
    "severity": "major",
    "instruction": "Soften: 'first study' → 'one of the first studies'. Brennan et al. 2019 reported a precursor that combined ERPs with eye-tracking during reading — it's not the same task but the 'first' framing is too strong.",
    "evidence_expected": "Brennan2019 (already cited) contradicts the 'first' claim"
  },
  {
    "file": "05_discussion.tex",
    "quote": "demonstrates that EEG fully captures attention",
    "type": "HUMAN_OVERCLAIM",
    "severity": "major",
    "instruction": "Replace 'demonstrates' with 'suggests'. We only showed this in the single-task setting — multi-task generalization is left as future work."
  },
  {
    "file": "03_methods.tex",
    "section": "§3.2",
    "type": "HUMAN_MISSING_CONTENT",
    "severity": "major",
    "instruction": "Add a paragraph describing how we handle subjects who failed the calibration step (n=3 of 23). Right now Methods only describes the 20 included subjects."
  },
  {
    "file": "04_results.tex",
    "line": 142,
    "type": "DISMISS_AUTO_FLAG",
    "signature_key": "32",
    "instruction": "The auto checker flagged '32' as a NUMBER_MISMATCH — it's the batch_size from dual_eeg_transformer.yaml. Add to dismissal registry."
  }
]
```

**Notes**:
- `file` OR `section` must be present; the script resolves both to a canonical `01_introduction.tex`-style filename.
- `line` and `quote` are mutually inferable — provide one and the script finds the other.
- `type` defaults to `HUMAN_SUGGESTION` if omitted; `severity` defaults to `--default-severity`.
- `DISMISS_AUTO_FLAG` is special: `signature_key` must match the auto flag being dismissed, and the reviser does NOT apply the instruction; instead it routes the entry to the dismissal registry.

---

## Format B — Markdown sections (typical advisor / co-author email)

Save as `human_review_input.md`. Use when the reviewer writes structured prose with headings — most common for advisor feedback emails or Notion exports.

```markdown
# Review of step2_draft_v3 by Prof. Chen, 2026-04-23

## 04_results.tex

### §4.2, paragraph 2

The 99.99% accuracy seems implausible — please double-check against Table 3.
Should be 99.97% per the held-out subjects (row 4 of Table 3). I suspect this
came from a stale copy of an earlier analysis.

### §4.3

Add a sentence about cross-subject generalization. Right now Results §4.3
ends abruptly without saying whether the held-out subjects are independent
of the training set. This was a reviewer pet peeve in the last submission.

## 01_introduction.tex

### §1.3 contribution list

The "first study to combine EEG with eye-gaze" wording overclaims.
Brennan2019 reported a precursor (different task, but still combines the
two modalities). Soften to "one of the first studies".

### §1.2 motivation

第二段 "neural correlates of attention" 缺少引用，請補一個關鍵綜述（建議 Posner 2016
或 Petersen & Posner 2012）。

## 05_discussion.tex

### §5.1

"demonstrates" 太強，改成 "suggests"。我們只有 single-task 證據，generalization
to multi-task 還沒測。
```

**Notes**:
- `## <heading>` sets the file scope (must match a known section name or filename).
- `### <heading>` sets the sub-location (free-form, copied into the flag's `location` block).
- Body text between headings becomes the `instruction`. The script auto-extracts `evidence_expected` from "should be X" / "expected X" / "應該是 X" patterns.
- Bilingual content is fine — English and Traditional Chinese keywords are both recognized for severity/type inference.

---

## Format C — Free text (margin notes, dictation, chat)

Save as `human_review_input.txt`. Use when the reviewer's input is unstructured — handwritten margin notes you transcribed, a chat message, dictation, etc. Each blank-line-separated paragraph becomes one flag.

```
04_results.tex: 99.99% looks wrong, should be 99.97 per Table 3.

Fig 3 的標題沒有 p-value，補一下。

§5.2 第二段 "demonstrates" 太強，改成 "suggests"。

01_introduction 缺少 motivation paragraph，第一段太短，加 1-2 句說明
為什麼這個問題重要。

p.7 的 N=20 在 §3 寫成 N=23，請統一。

整體來說 Results 寫得不錯，Methods 還可以再清楚一點，Discussion 有點冗長。
```

**Notes**:
- The script tries to extract location from leading tokens: `04_results.tex`, `Fig 3`, `§5.2`, `Section 4.2`, `p.7`, or section names like `Results`/`Methods`/`introduction`.
- When location can't be confidently extracted, the flag is stamped with `_needs_resolution: ["location.file"]` (or `"location.line and quote"`), and the journal-review LLM resolution pass fills in the missing field by reading the comment in context.
- The last paragraph in the example above has no specific location — it would land as a `HUMAN_SUGGESTION` with `_needs_resolution: ["location.file"]`. Either resolve it manually before ingest, or let the LLM resolution pass handle it.

---

## Invocation examples

```bash
# Single advisor file (markdown)
python scripts/ingest_human_review.py \
  --draft-dir step2_draft_v3 \
  --input human_review_input.md \
  --output step3_review_r1_human.json \
  --reviewer-name "Prof. Chen" \
  --reviewer-role advisor \
  --default-severity major

# Multiple reviewers in one round — use --id-offset to keep IDs distinct
python scripts/ingest_human_review.py --input advisor.md --output advisor_flags.json \
  --reviewer-name "Prof. Chen" --reviewer-role advisor --id-offset 0
python scripts/ingest_human_review.py --input coauthor.md --output coauthor_flags.json \
  --reviewer-name "Dr. Park" --reviewer-role co_author --id-offset 100
# Then merge advisor_flags.json + coauthor_flags.json into step3_review_r1_human.json
# at Phase 3d compile time (the journal-review LLM does the merge + dedup pass).

# Free-text dictation / chat transcript
python scripts/ingest_human_review.py \
  --draft-dir step2_draft_v3 \
  --input human_review_input.txt \
  --format freetext \
  --output step3_review_r1_human.json \
  --reviewer-name "self" --reviewer-role self
```

---

## What the script outputs

Whichever format you use, the output is the same canonical schema:

```json
{
  "review_round": 1,
  "origin": "human",
  "reviewer_metadata": {
    "reviewer_name": "Prof. Chen",
    "reviewer_role": "advisor",
    "intake_timestamp": "2026-04-23T14:30:00"
  },
  "flags": [
    {
      "id": "H001",
      "type": "HUMAN_NUMBER_FEEDBACK",
      "severity": "critical",
      "origin": "human",
      "default_decision": "accept",
      "location": {"file": "04_results.tex", "line": 88},
      "quote": "achieves 99.99\\% accuracy on the held-out test set",
      "evidence_expected": "99.97% per Table 3 row 4",
      "instruction": "Replace 99.99 with 99.97 ...",
      "signature_key": "99.99",
      "human_metadata": {
        "reviewer_name": "Prof. Chen",
        "reviewer_role": "advisor",
        "raw_text": "(original verbatim comment)",
        "intake_timestamp": "2026-04-23T14:30:00"
      }
    }
  ]
}
```

The flag list is then merged into `step3_review_r{N}.json` alongside auto and AI flags, with the unified file driving CP2 triage and `journal-revise`. See `references/human_review_input_formats.md` for the field-by-field reference.
