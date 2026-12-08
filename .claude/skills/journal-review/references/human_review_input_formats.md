# Human Review Input Formats

`scripts/ingest_human_review.py` converts human-supplied review feedback into the same flag schema produced by `hard_checks.py` and the LLM semantic review (Phase 3b/3c). All three sources land in `step3_review_r{N}.json` so `journal-revise` consumes them uniformly.

This reference documents the three accepted input formats, when to use each, and how the script handles ambiguity.

---

## Format A — Pre-structured JSON (most reliable)

Use when feedback is already organized (e.g., a co-author replied with a structured list, or you transcribed comments into a spreadsheet you can serialize).

```json
[
  {
    "file": "04_results.tex",
    "line": 88,
    "quote": "achieves 99.99\\% accuracy on the held-out test set",
    "type": "HUMAN_NUMBER_FEEDBACK",
    "severity": "critical",
    "instruction": "Replace 99.99 with 99.97 — the latter is what Table 3 row 4 reports.",
    "evidence_expected": "99.97% per Table 3 row 4"
  },
  {
    "file": "01_introduction.tex",
    "section": "§1.3",
    "quote": "first study to combine EEG with eye-gaze",
    "type": "HUMAN_OVERCLAIM",
    "severity": "major",
    "instruction": "Soften: 'first study' → 'one of the first studies'. Brennan2019 reported a precursor.",
    "evidence_expected": "Brennan2019 cited but contradicts the 'first' claim"
  }
]
```

**Fields the script accepts directly** (anything else is preserved in `human_metadata.raw_text`):

| Field | Required? | Notes |
|---|---|---|
| `file` | one of `file` or `section` | Filename like `04_results.tex` or label like `Results §4.2` |
| `line` | optional | Resolves `quote` automatically if omitted |
| `quote` | optional | Resolves `line` automatically if omitted |
| `type` | optional | Defaults to inferred `HUMAN_*` type |
| `severity` | optional | Defaults inferred from text or `--default-severity` |
| `instruction` | recommended | Otherwise `_raw_text` becomes the instruction |
| `evidence_expected` | optional | Otherwise extracted from "should be X" patterns |

---

## Format B — Markdown sections (common for PI / advisor feedback)

Use when the human writes feedback as a structured note (email, Markdown file, Notion page they exported). Heading hierarchy maps to location:

- `## <file or section>` — sets the file scope (one of `01_introduction.tex`, `Results`, `§4`, etc.). The script resolves these to canonical filenames.
- `### <sub-location>` — sets the sub-location (e.g., `§4.2 paragraph 2`, `Fig 3 caption`)
- Body lines until the next heading become the comment body

```markdown
## 04_results.tex

### §4.2, paragraph 2
The 99.99% accuracy seems implausible — please double-check against Table 3.
Should be 99.97% per the row 4 reading of the held-out test set.

### §4.3
Add a sentence about cross-subject generalization. Right now Results §4.3
ends abruptly without saying whether the held-out subjects are independent
of the training set.

## 01_introduction.tex

### §1.3 contribution list
The "first study to combine EEG with eye-gaze" wording overclaims.
Brennan2019 reported a precursor. Soften to "one of the first studies".
```

The script also recognises `- **Location:** §X.Y` bullets inline, in case you embed location markers without a heading.

---

## Format C — Free text (best-effort, with `_needs_resolution` markers)

Use when the human gave you unstructured feedback (chat message, dictation, transcribed handwritten margin notes). The script tries to extract location from leading tokens — `04_results.tex`, `p.5`, `Fig 3`, `§4.2`, `Section 4.2`, or section names like `Results` / `Methods`. Each blank-line-separated paragraph becomes one flag.

```
04_results.tex: 99.99% looks wrong, should be 99.97

Fig 3 的標題沒有 p-value，補一下

§5.2 第二段 "demonstrates" 太強，改成 "suggests"

introduction 缺少 motivation，第一段太短
```

When the script cannot extract a file, it stamps `_needs_resolution: ["location.file"]` on the flag. The journal-review skill's Phase 3f then asks the LLM to read the comment in context and finalize the location before merging into `step3_review_r{N}.json`.

---

## How the script handles ambiguity

| Missing field | Strategy |
|---|---|
| `file` | Script stamps `_needs_resolution: ["location.file"]`. LLM resolves by reading the comment + draft. |
| `line` and `quote` | Script stamps `_needs_resolution: ["location.line and quote"]`. LLM picks the best matching sentence from the file. |
| `type` | Heuristic inferred from keywords (`rewrite`, `cite`, `figure`, `overclaim`, etc.). Falls back to `HUMAN_SUGGESTION`. |
| `severity` | Heuristic inferred from keywords (`wrong` → critical, `should` → major, `consider` → minor). Falls back to `--default-severity`. |
| `instruction` | Falls back to `_raw_text` (the body of the comment). |
| `evidence_expected` | Tries to extract from "should be X" / "expected X" / "應該是 X" patterns. Falls back to a generic placeholder. |

**LLM resolution pass** (Phase 3f Step 2): after the script runs, the journal-review skill iterates over flags with `_needs_resolution`, reads each one in context, and rewrites the missing fields. Only then are flags merged into `step3_review_r{N}.json`.

---

## Default decision: `accept`

Every human-origin flag gets `default_decision: "accept"` because the human already authored the feedback — there's no need to ask them again at CP2 triage. The triage UI still shows human flags (so the user can see what's pending) but pre-marks them as accepted. The user can override to `dismiss` or `override` for any individual flag.

This mirrors the principle: **the author is the source of truth for human-origin flags, not the LLM.**

---

## Reviewer metadata

`--reviewer-name` and `--reviewer-role` are written into every flag's `human_metadata` block:

```json
"human_metadata": {
  "reviewer_name": "Prof. Chen",
  "reviewer_role": "advisor",
  "raw_text": "the original full comment body, preserved verbatim",
  "intake_timestamp": "2026-04-23T14:30:00"
}
```

Roles are: `self`, `advisor`, `co_author`, `peer_reviewer`, `editor`, `other`. Downstream tooling (revise's CP2 triage, polish's tone calibration) may weight feedback differently by role.

---

## Workflow summary

1. Human gives you feedback in any of the three formats above (save as `human_review_input.md` / `.json` / `.txt` in the session folder).
2. Run `python scripts/ingest_human_review.py --input ... --output step3_review_r{N}_human.json`.
3. The journal-review skill resolves any `_needs_resolution` markers in a Phase 3f LLM pass.
4. The final flags are merged into `step3_review_r{N}.json` alongside auto-checks and AI semantic flags.
5. `journal-revise` reads the unified file at CP2 — every flag uses the same schema, so triage is one loop.

---

## Edge cases worth knowing

- **Multiple reviewers in one round**: run the script once per reviewer file, using `--id-offset` so IDs don't collide (e.g., advisor flags H001..H010, co-author flags H011..H020). Then merge.
- **Reviewer flags an issue the auto-check already caught**: that's fine — the LLM Phase 3d deduplication pass (already in SKILL.md) will collapse them, preferring the human flag's `instruction` because the human's wording is more specific to your context.
- **Reviewer dismissal request** ("you flagged 99.99% but it's correct"): record this as a flag with `type: "DISMISS_AUTO_FLAG"`, `signature_key` matching the auto-flag's signature, and process at Phase 3e to update the dismissal registry. Do not let it become a standalone fix instruction.
