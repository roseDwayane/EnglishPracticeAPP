#!/usr/bin/env python3
"""
Post-Revise Verification (journal-revise Phase 2d)

Confirms that a revision round actually resolved every mechanically-checkable
flag from the review, and flags regressions where the rewrite introduced new
hard-check failures that were not present in the previous draft.

Design
------
Mechanical flag types (NUMBER_MISMATCH, MISSING_CITATION, BROKEN_REF,
ORPHAN_FIGURE, OVER_BUDGET, UNDER_BUDGET, SYMBOL_CONFLICT, …) can be
re-verified by re-running hard_checks.py on the revised draft and comparing
the signature field on each flag. If a signature from the review JSON is
still present in the after-dir hard-checks output, the flag is unresolved.

Semantic flag types (HALLUCINATION, OVERCLAIM, UNDERCLAIM, EXAGGERATION,
LOGIC_BREAK, CROSS_SECTION_INCONSISTENCY, VISUAL_TEXT_MISMATCH, EXPENDABLE,
MISATTRIBUTION, PHANTOM_CITATION, …) require human judgement to re-verify
and are reported separately as 'requires_manual_review'.

Regressions are new mechanical flags that appear in the after-dir but did
not exist in the before-dir — a signal that a rewrite broke something that
was previously clean.

Usage
-----
    python verify_revision.py \
        --before-dir Journal/.../step2_draft_v1 \
        --after-dir  Journal/.../step4_draft_v2 \
        --review     Journal/.../step3_review_r1.json \
        --preprocess-dir Journal/.../step1_preprocess \
        --bib-file   Journal/.../references.bib \
        --extra-source-paths 4_Experiments/configs/foo.yaml \
        --dismissal-registry Journal/.../_dismissal_registry.json \
        --output     Journal/.../step4_draft_v2/_verify_report.json
"""

import argparse
import glob
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from datetime import datetime


MECHANICAL_TYPES = {
    "NUMBER_MISMATCH",
    "NUMBER_NOT_IN_SOURCE",
    "MISSING_CITATION",
    "PHANTOM_CITATION",  # mechanical if key simply absent from .bib
    "ORPHAN_BIB_ENTRY",
    "BROKEN_REF",
    "ORPHAN_FIGURE",
    "MISSING_FIGURE_FLOATS",
    "OVER_BUDGET",
    "UNDER_BUDGET",
    "SYMBOL_CONFLICT",
}

SEMANTIC_TYPES = {
    "HALLUCINATION",
    "OVERCLAIM",
    "UNDERCLAIM",
    "EXAGGERATION",
    "LOGIC_BREAK",
    "CROSS_SECTION_INCONSISTENCY",
    "VISUAL_TEXT_MISMATCH",
    "MISATTRIBUTION",
    "EXPENDABLE",
    "TONE_MISMATCH",
}


def run_hard_checks(
    draft_dir: Path,
    bib_file: Path | None,
    preprocess_dir: Path | None,
    blueprint: Path | None,
    analysis_summary: Path | None,
    extra_source_paths: str,
    dismissal_registry: Path | None,
) -> dict:
    """Invoke hard_checks.py against a draft dir and return parsed output."""
    script = Path(__file__).resolve().parent.parent.parent / "journal-review" / "scripts" / "hard_checks.py"
    if not script.exists():
        raise FileNotFoundError(f"Cannot locate hard_checks.py at {script}")

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        out_path = Path(tmp.name)

    cmd = [sys.executable, str(script), "--draft-dir", str(draft_dir), "--output", str(out_path)]
    if bib_file:
        cmd += ["--bib-file", str(bib_file)]
    if preprocess_dir:
        cmd += ["--preprocess-dir", str(preprocess_dir)]
    if blueprint:
        cmd += ["--blueprint", str(blueprint)]
    if analysis_summary:
        cmd += ["--analysis-summary", str(analysis_summary)]
    if extra_source_paths:
        cmd += ["--extra-source-paths", extra_source_paths]
    if dismissal_registry:
        cmd += ["--dismissal-registry", str(dismissal_registry)]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"hard_checks.py failed for {draft_dir}:\n{result.stderr}")
    return json.loads(out_path.read_text(encoding="utf-8"))


def classify(flag: dict) -> str:
    t = flag.get("type", "")
    if t in SEMANTIC_TYPES:
        return "semantic"
    if t in MECHANICAL_TYPES:
        return "mechanical"
    # Unknown types: be conservative — ask a human to confirm.
    return "semantic"


# ---------------------------------------------------------------------------
# Pass B audits
# ---------------------------------------------------------------------------

CITE_RE = re.compile(r"\\cite[a-zA-Z]*\{([^}]+)\}")
REF_RE = re.compile(r"\\ref\{((?:fig|tab|eq|sec|alg):[^}]+)\}")
SUBSECTION_RE = re.compile(r"^\\(?:sub)?(?:sub)?section\*?\{([^}]+)\}", re.MULTILINE)


def extract_cite_keys(text: str) -> set[str]:
    keys: set[str] = set()
    for m in CITE_RE.finditer(text):
        for k in m.group(1).split(","):
            k = k.strip()
            if k:
                keys.add(k)
    return keys


def extract_ref_keys(text: str) -> set[str]:
    return {m.group(1) for m in REF_RE.finditer(text)}


def section_from_filename(name: str) -> str | None:
    """Map '03_methods.tex' → 'methods'. Returns None for unrecognized names."""
    m = re.match(r"^\d{2}_([a-z_]+)\.tex$", name)
    return m.group(1) if m else None


def load_section_manifests(glob_pattern: str) -> dict[str, dict]:
    """Load all _section_context_<section>.json files matching the glob.
    Returns {section_name: manifest_dict}."""
    out: dict[str, dict] = {}
    if not glob_pattern:
        return out
    for path_str in glob.glob(glob_pattern):
        path = Path(path_str)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        section = data.get("section")
        if section:
            out[section] = data
    return out


def manifest_allowed_refs(manifest: dict) -> set[str]:
    """Pull figure/table/equation labels mentioned anywhere in the manifest's
    blueprint excerpts + subsection outline. We treat any 'fig:N' / 'tab:N' /
    'eq:N' string mentioned in the allocated material as in-allocation, plus
    any bare 'Fig N' / 'Table N' / 'Eq N' patterns which Pass B may turn into
    \\ref{fig:N} etc. This is intentionally permissive — Pass B's
    bounded-universe rule is about cite keys and *new* refs, not about
    re-formatting existing references."""
    text_chunks: list[str] = []
    excerpts = manifest.get("blueprint_excerpts") or {}
    for v in excerpts.values():
        if isinstance(v, str):
            text_chunks.append(v)
    for sub in manifest.get("subsection_outline") or []:
        if isinstance(sub, dict) and isinstance(sub.get("body"), str):
            text_chunks.append(sub["body"])
    blob = "\n".join(text_chunks)

    allowed: set[str] = set()
    for m in re.finditer(r"\b(fig|tab|eq|sec|alg):([A-Za-z0-9_-]+)", blob):
        allowed.add(f"{m.group(1)}:{m.group(2)}")
    # Also accept bare "Fig N" / "Table N" / "Eq N" as implicit eq:N / fig:N etc.
    for kind, prefix in (("[Ff]ig\\.?", "fig"), ("[Tt]able", "tab"),
                         ("[Ee]q(?:uation)?\\.?", "eq"),
                         ("[Aa]lg(?:orithm)?\\.?", "alg")):
        for m in re.finditer(rf"{kind}\s*([0-9]+)\b", blob):
            allowed.add(f"{prefix}:{m.group(1)}")
    return allowed


def audit_pass_b_bounded_universe(
    before_dir: Path, after_dir: Path, manifests: dict[str, dict]
) -> dict[str, list[dict]]:
    """For each section, find cite/ref keys introduced after Pass A (i.e.,
    present in after-dir but not in before-dir) and confirm they are inside
    the section's blueprint allocation. Out-of-allocation additions are
    Pass B violations."""
    cite_violations: list[dict] = []
    ref_violations: list[dict] = []

    for tex_path in sorted(after_dir.glob("*.tex")):
        section = section_from_filename(tex_path.name)
        if section is None:
            continue
        manifest = manifests.get(section)
        if manifest is None:
            continue  # no manifest → nothing to audit against (Pass B may have skipped this section)

        before_path = before_dir / tex_path.name
        before_text = (
            before_path.read_text(encoding="utf-8", errors="ignore")
            if before_path.exists()
            else ""
        )
        after_text = tex_path.read_text(encoding="utf-8", errors="ignore")

        new_cites = extract_cite_keys(after_text) - extract_cite_keys(before_text)
        allowed_cites = set(manifest.get("citation_keys_allocated") or [])
        for key in sorted(new_cites - allowed_cites):
            cite_violations.append(
                {
                    "section": section,
                    "file": tex_path.name,
                    "added_cite_key": key,
                    "allocated_keys_count": len(allowed_cites),
                    "guidance": (
                        "Either add the key to blueprint §6 evidence mapping for "
                        f"{section} (preferred), or remove the cite. Pass B may "
                        "not introduce cite keys outside the section's allocation."
                    ),
                }
            )

        new_refs = extract_ref_keys(after_text) - extract_ref_keys(before_text)
        allowed_refs = manifest_allowed_refs(manifest)
        for ref in sorted(new_refs - allowed_refs):
            ref_violations.append(
                {
                    "section": section,
                    "file": tex_path.name,
                    "added_ref_key": ref,
                    "guidance": (
                        f"\\ref{{{ref}}} is not in {section}'s blueprint allocation. "
                        "Either add the figure/table/equation to blueprint §6 for "
                        f"{section}, or remove the \\ref."
                    ),
                }
            )

    return {"cite_violations": cite_violations, "ref_violations": ref_violations}


def diff_subsections_touched(before_dir: Path, after_dir: Path) -> dict[str, list[str]]:
    """Heuristic: for each .tex in after-dir, line-diff against before-dir,
    and for each differing hunk find the nearest preceding \\subsection{}
    heading. Return {filename: [subsection_titles_touched]}."""
    out: dict[str, list[str]] = {}
    for tex_path in sorted(after_dir.glob("*.tex")):
        before_path = before_dir / tex_path.name
        if not before_path.exists():
            out[tex_path.name] = ["(entire file is new)"]
            continue
        before_lines = before_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        after_lines = tex_path.read_text(encoding="utf-8", errors="ignore").splitlines()

        if before_lines == after_lines:
            continue

        # Build subsection index from after-dir
        subsection_at_line: list[str] = []
        current = "(no subsection — section preamble)"
        for line in after_lines:
            m = re.match(r"^\\(?:sub)?(?:sub)?section\*?\{([^}]+)\}", line)
            if m:
                current = m.group(1)
            subsection_at_line.append(current)

        # Find changed line indices via simple set diff (cheap; not a true diff)
        before_set = set(enumerate(before_lines))
        touched: set[str] = set()
        for i, line in enumerate(after_lines):
            if i >= len(before_lines) or before_lines[i] != line:
                touched.add(subsection_at_line[i] if i < len(subsection_at_line) else "(end of file)")

        if touched:
            out[tex_path.name] = sorted(touched)
    return out


def audit_pass_b_log_coverage(
    before_dir: Path,
    after_dir: Path,
    revision_log_path: Path | None,
) -> list[dict]:
    """Soft warning audit: every subsection that appears in the diff between
    before-dir and after-dir should have a matching mention in the revision
    log. Returns list of untracked-change records (filename + subsection
    title) — this is informational, not blocking."""
    if revision_log_path is None or not revision_log_path.exists():
        return []
    log_text = revision_log_path.read_text(encoding="utf-8", errors="ignore")
    log_lower = log_text.lower()

    touched = diff_subsections_touched(before_dir, after_dir)
    untracked: list[dict] = []
    for filename, subs in touched.items():
        # File-level mention is the floor (filename or e.g. "Methods")
        section_key = section_from_filename(filename) or filename
        if section_key.lower() not in log_lower and filename.lower() not in log_lower:
            untracked.append(
                {
                    "file": filename,
                    "subsections_touched": subs,
                    "issue": "file not mentioned in _revision_log.md",
                }
            )
            continue
        # Subsection-level mention is the per-subsection log requirement
        for sub in subs:
            sub_lower = sub.lower()
            if sub_lower.startswith("(") and sub_lower.endswith(")"):
                continue  # synthetic markers like "(entire file is new)"
            if sub_lower not in log_lower:
                untracked.append(
                    {
                        "file": filename,
                        "subsection_title": sub,
                        "issue": "subsection touched but not mentioned in revision log",
                    }
                )
    return untracked


def main():
    ap = argparse.ArgumentParser(description="Verify that a revision resolved review flags without regressing")
    ap.add_argument("--before-dir", required=True, help="Draft directory the review was run against (step2_draft_vN or step4_draft_vN)")
    ap.add_argument("--after-dir", required=True, help="Revised draft directory (step4_draft_v{N+1})")
    ap.add_argument("--review", required=True, help="step3_review_r{N}.json that drove this revision")
    ap.add_argument("--preprocess-dir", default="", help="step1_preprocess/ path")
    ap.add_argument("--bib-file", default="", help="references.bib path")
    ap.add_argument("--blueprint", default="", help="step1_blueprint.md path")
    ap.add_argument("--analysis-summary", default="", help="analysis_summary.md path")
    ap.add_argument("--extra-source-paths", default="", help="Comma-separated extras forwarded to hard_checks.py")
    ap.add_argument("--dismissal-registry", default="", help="_dismissal_registry.json path")
    ap.add_argument(
        "--section-context-glob",
        default="",
        help="Glob for _section_context_<section>.json manifests (Pass B Tier-1 outputs). "
        "Used to audit that Pass B did not introduce cite/ref keys outside the "
        "blueprint allocation for each section.",
    )
    ap.add_argument(
        "--revision-log",
        default="",
        help="Path to _revision_log.md. Used to soft-check that every subsection "
        "the diff touched is mentioned in the per-subsection log (warning only).",
    )
    ap.add_argument("--output", required=True, help="Output JSON report path")
    args = ap.parse_args()

    before_dir = Path(args.before_dir)
    after_dir = Path(args.after_dir)
    review_path = Path(args.review)
    for p, label in ((before_dir, "before-dir"), (after_dir, "after-dir"), (review_path, "review")):
        if not p.exists():
            print(f"ERROR: {label} not found: {p}", file=sys.stderr)
            sys.exit(1)

    review = json.loads(review_path.read_text(encoding="utf-8"))
    review_flags = review.get("flags", []) if isinstance(review, dict) else []

    shared = dict(
        bib_file=Path(args.bib_file) if args.bib_file else None,
        preprocess_dir=Path(args.preprocess_dir) if args.preprocess_dir else None,
        blueprint=Path(args.blueprint) if args.blueprint else None,
        analysis_summary=Path(args.analysis_summary) if args.analysis_summary else None,
        extra_source_paths=args.extra_source_paths,
        dismissal_registry=Path(args.dismissal_registry) if args.dismissal_registry else None,
    )

    print(f"Running hard_checks against before-dir: {before_dir}", file=sys.stderr)
    before_result = run_hard_checks(before_dir, **shared)
    print(f"Running hard_checks against after-dir:  {after_dir}", file=sys.stderr)
    after_result = run_hard_checks(after_dir, **shared)

    before_sigs = {f.get("signature"): f for f in before_result.get("flags", []) if f.get("signature")}
    after_sigs = {f.get("signature"): f for f in after_result.get("flags", []) if f.get("signature")}

    resolved: list[dict] = []
    unresolved: list[dict] = []
    requires_manual_review: list[dict] = []

    for flag in review_flags:
        kind = classify(flag)
        sig = flag.get("signature")
        entry = {
            "id": flag.get("id"),
            "type": flag.get("type"),
            "severity": flag.get("severity"),
            "location": flag.get("location"),
            "signature": sig,
        }
        if kind == "mechanical":
            if not sig:
                entry["note"] = "no signature on review flag — cannot auto-verify"
                requires_manual_review.append(entry)
                continue
            if sig in after_sigs:
                entry["still_flagged_as"] = after_sigs[sig].get("id")
                unresolved.append(entry)
            else:
                resolved.append(entry)
        else:
            entry["note"] = "semantic flag — needs human re-review"
            requires_manual_review.append(entry)

    # Regressions: flags present after revision that were not present before.
    # Only report mechanical types here (semantic flags are never produced by
    # hard_checks anyway).
    regressions: list[dict] = []
    for sig, flag in after_sigs.items():
        if sig in before_sigs:
            continue
        regressions.append({
            "id": flag.get("id"),
            "type": flag.get("type"),
            "severity": flag.get("severity"),
            "location": flag.get("location"),
            "quote": flag.get("quote"),
            "signature": sig,
        })

    # ------------------------------------------------------------------
    # Pass B audits — bounded-universe compliance + log coverage
    # ------------------------------------------------------------------
    manifests = load_section_manifests(args.section_context_glob)
    pass_b_audit = audit_pass_b_bounded_universe(before_dir, after_dir, manifests)
    cite_violations = pass_b_audit["cite_violations"]
    ref_violations = pass_b_audit["ref_violations"]

    revision_log_path = Path(args.revision_log) if args.revision_log else None
    untracked_changes = audit_pass_b_log_coverage(
        before_dir, after_dir, revision_log_path
    )

    report = {
        "check_type": "post_revise_verification",
        "timestamp": datetime.now().isoformat(),
        "before_dir": str(before_dir),
        "after_dir": str(after_dir),
        "review": str(review_path),
        "summary": {
            "review_flag_total": len(review_flags),
            "resolved_count": len(resolved),
            "unresolved_count": len(unresolved),
            "requires_manual_review_count": len(requires_manual_review),
            "regression_count": len(regressions),
            "pass_b_manifests_loaded": len(manifests),
            "pass_b_cite_violation_count": len(cite_violations),
            "pass_b_ref_violation_count": len(ref_violations),
            "pass_b_untracked_change_count": len(untracked_changes),
        },
        "resolved": resolved,
        "unresolved": unresolved,
        "requires_manual_review": requires_manual_review,
        "regressions": regressions,
        "pass_b_violations": {
            "cite_keys_outside_allocation": cite_violations,
            "refs_outside_allocation": ref_violations,
        },
        "pass_b_untracked_changes": untracked_changes,
    }

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    s = report["summary"]
    print(
        f"\nVerification complete: "
        f"{s['resolved_count']} resolved, "
        f"{s['unresolved_count']} unresolved, "
        f"{s['requires_manual_review_count']} need manual review, "
        f"{s['regression_count']} regressions",
        file=sys.stderr,
    )
    if s["pass_b_manifests_loaded"]:
        print(
            f"Pass B audit: {s['pass_b_manifests_loaded']} section manifests, "
            f"{s['pass_b_cite_violation_count']} cite violations, "
            f"{s['pass_b_ref_violation_count']} ref violations, "
            f"{s['pass_b_untracked_change_count']} untracked changes (warning)",
            file=sys.stderr,
        )
    elif args.section_context_glob:
        print(
            "Pass B audit: no manifests matched --section-context-glob "
            "(skipping bounded-universe checks)",
            file=sys.stderr,
        )
    print(f"Output: {out}", file=sys.stderr)

    # Exit non-zero on hard failures so CI / meta-skills can gate. Untracked
    # changes are informational (heuristic), so they do NOT affect exit code.
    blocking = (
        s["unresolved_count"]
        or s["regression_count"]
        or s["pass_b_cite_violation_count"]
        or s["pass_b_ref_violation_count"]
    )
    if blocking:
        sys.exit(2)


if __name__ == "__main__":
    main()
