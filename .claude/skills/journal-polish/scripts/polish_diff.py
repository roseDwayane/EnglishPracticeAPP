#!/usr/bin/env python3
"""Semantic-preservation verifier for the journal-polish skill (Step 5).

Polish is "translation, not re-argumentation": same claims, same evidence,
same strength — better prose. The SKILL.md's red lines say polish must
not change a number, a citation key, a reference key, a label, or the
set of equations. This script enforces those red lines by diffing each
polished section against its revise input.

Diff dimensions per section file:

  numbers       Numeric tokens (with units / comparators / ranges) present
                in the revise input must still be present in the polished
                output, and vice versa. New or removed numbers are flagged.

  cite_keys     The set of \\cite{key} keys must be identical.

  ref_keys      The set of \\ref{...} / \\eqref{...} / \\autoref{...} keys
                must be identical.

  labels        The set of \\label{...} identifiers must be identical.

  equations     The count of \\begin{equation|align} environments must
                match. (Polish is not allowed to add or drop equations;
                that is Methods-layer work in Step 2 / Step 4.)

  algorithms    The count of \\begin{algorithm} environments must match.

The diff is per section. The script reports JSON to stdout and a
human-readable summary to stderr, and exits non-zero if any preservation
violation is found. The verifier is deliberately strict by default —
polish that genuinely needs to change one of these dimensions should be
escalated to revise (Step 4), not silently land in polish.

Usage:

  python polish_diff.py \\
      --before-dir <session>/step4_draft_v{N}/ \\
      --after-dir  <session>/step5_polished/ \\
      [--output    <path>/_polish_diff_report.json] \\
      [--allow-equation-relabel]   # tolerate label rename if count matches

The script does NOT compare the abstract (00_abstract.tex) against an
upstream file — the abstract is generated fresh in Phase 5c. Use
polish_checks.py --mode abstract for the abstract's own rules.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass, field, asdict


# --------------------------------------------------------------------------
# Section-file matching (revise output → polish output)
# --------------------------------------------------------------------------

SECTION_FILES = [
    "01_introduction.tex",
    "02_related_work.tex",
    "03_methods.tex",
    "04_results.tex",
    "05_discussion.tex",
    "06_conclusion.tex",
]


# --------------------------------------------------------------------------
# Extractors
# --------------------------------------------------------------------------

CITE_RE = re.compile(r"\\cite[a-zA-Z]*\{([^}]+)\}")
REF_RE = re.compile(r"\\(?:ref|eqref|autoref|pageref|cref|Cref)\{([^}]+)\}")
LABEL_RE = re.compile(r"\\label\{([^}]+)\}")
EQ_ENV_RE = re.compile(
    r"\\begin\{(equation\*?|align\*?|gather\*?|multline\*?|eqnarray\*?)\}"
)
ALG_ENV_RE = re.compile(r"\\begin\{algorithm\*?\}")

# Numbers: integers, decimals, percentages, p-values, ranges, with optional
# units. Mirrors polish_checks.py and adds the units common in our pipeline.
_NUMBER_RE = re.compile(
    r"(?:[<>]=?\s*)?"
    r"\d+(?:\.\d+)?"
    r"(?:\s*[\u2013\u2014\-]\s*\d+(?:\.\d+)?)?"
    r"(?:\s*(?:%|\\%|ms|Hz|s\b|min|sec|samples|V|dB|bpm))?"
)


def normalize_number(tok: str) -> str:
    t = re.sub(r"\s+", "", tok.strip())
    t = t.replace("\u2013", "-").replace("\u2014", "-")
    t = t.replace("\\%", "%")
    return t


def extract_cite_keys(text: str) -> set[str]:
    keys: set[str] = set()
    for m in CITE_RE.finditer(text):
        for key in m.group(1).split(","):
            key = key.strip()
            if key:
                keys.add(key)
    return keys


def extract_ref_keys(text: str) -> set[str]:
    keys: set[str] = set()
    for m in REF_RE.finditer(text):
        for key in m.group(1).split(","):
            key = key.strip()
            if key:
                keys.add(key)
    return keys


def extract_labels(text: str) -> set[str]:
    return {m.group(1).strip() for m in LABEL_RE.finditer(text)}


def count_equation_envs(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for m in EQ_ENV_RE.finditer(text):
        env = m.group(1)
        counts[env] = counts.get(env, 0) + 1
    return counts


def count_algorithms(text: str) -> int:
    return len(ALG_ENV_RE.findall(text))


def extract_numbers(text: str) -> list[str]:
    return [normalize_number(m.group(0)) for m in _NUMBER_RE.finditer(text)]


# --------------------------------------------------------------------------
# Per-section diff
# --------------------------------------------------------------------------


@dataclass
class Violation:
    section: str
    kind: str
    severity: str  # "blocking" | "warning"
    detail: str


@dataclass
class SectionDiff:
    section: str
    before_path: str
    after_path: str
    numbers_added: list[str] = field(default_factory=list)
    numbers_removed: list[str] = field(default_factory=list)
    cite_keys_added: list[str] = field(default_factory=list)
    cite_keys_removed: list[str] = field(default_factory=list)
    ref_keys_added: list[str] = field(default_factory=list)
    ref_keys_removed: list[str] = field(default_factory=list)
    labels_added: list[str] = field(default_factory=list)
    labels_removed: list[str] = field(default_factory=list)
    equation_count_before: dict[str, int] = field(default_factory=dict)
    equation_count_after: dict[str, int] = field(default_factory=dict)
    algorithm_count_before: int = 0
    algorithm_count_after: int = 0


def multiset_diff(before: list[str], after: list[str]) -> tuple[list[str], list[str]]:
    cb = Counter(before)
    ca = Counter(after)
    added: list[str] = []
    removed: list[str] = []
    for tok, n_after in ca.items():
        n_before = cb.get(tok, 0)
        if n_after > n_before:
            added.extend([tok] * (n_after - n_before))
    for tok, n_before in cb.items():
        n_after = ca.get(tok, 0)
        if n_before > n_after:
            removed.extend([tok] * (n_before - n_after))
    return added, removed


def diff_section(
    section: str,
    before_path: str,
    after_path: str,
    allow_equation_relabel: bool,
) -> tuple[SectionDiff, list[Violation]]:
    with open(before_path, "r", encoding="utf-8") as f:
        before = f.read()
    with open(after_path, "r", encoding="utf-8") as f:
        after = f.read()

    diff = SectionDiff(section=section, before_path=before_path, after_path=after_path)
    violations: list[Violation] = []

    nb_before = extract_numbers(before)
    nb_after = extract_numbers(after)
    diff.numbers_added, diff.numbers_removed = multiset_diff(nb_before, nb_after)
    for n in diff.numbers_added:
        violations.append(Violation(
            section=section, kind="NUMBER_ADDED", severity="blocking",
            detail=f"Number '{n}' appears in polished output but not in revise input.",
        ))
    for n in diff.numbers_removed:
        violations.append(Violation(
            section=section, kind="NUMBER_REMOVED", severity="blocking",
            detail=f"Number '{n}' present in revise input was dropped during polish.",
        ))

    cites_before = extract_cite_keys(before)
    cites_after = extract_cite_keys(after)
    diff.cite_keys_added = sorted(cites_after - cites_before)
    diff.cite_keys_removed = sorted(cites_before - cites_after)
    for k in diff.cite_keys_added:
        violations.append(Violation(
            section=section, kind="CITE_KEY_ADDED", severity="blocking",
            detail=f"\\cite{{{k}}} added during polish — polish cannot introduce new citations.",
        ))
    for k in diff.cite_keys_removed:
        violations.append(Violation(
            section=section, kind="CITE_KEY_REMOVED", severity="blocking",
            detail=f"\\cite{{{k}}} present in revise input was removed during polish.",
        ))

    refs_before = extract_ref_keys(before)
    refs_after = extract_ref_keys(after)
    diff.ref_keys_added = sorted(refs_after - refs_before)
    diff.ref_keys_removed = sorted(refs_before - refs_after)
    for k in diff.ref_keys_added:
        violations.append(Violation(
            section=section, kind="REF_KEY_ADDED", severity="blocking",
            detail=f"\\ref{{{k}}} added during polish — polish cannot introduce new cross-references.",
        ))
    for k in diff.ref_keys_removed:
        violations.append(Violation(
            section=section, kind="REF_KEY_REMOVED", severity="blocking",
            detail=f"\\ref{{{k}}} present in revise input was removed during polish.",
        ))

    labels_before = extract_labels(before)
    labels_after = extract_labels(after)
    diff.labels_added = sorted(labels_after - labels_before)
    diff.labels_removed = sorted(labels_before - labels_after)
    if allow_equation_relabel and len(labels_after) == len(labels_before):
        for k in diff.labels_added:
            violations.append(Violation(
                section=section, kind="LABEL_RELABELED", severity="warning",
                detail=f"\\label{{{k}}} appears new but label count matches — possible rename.",
            ))
        for k in diff.labels_removed:
            violations.append(Violation(
                section=section, kind="LABEL_RELABELED", severity="warning",
                detail=f"\\label{{{k}}} removed but label count matches — possible rename.",
            ))
    else:
        for k in diff.labels_added:
            violations.append(Violation(
                section=section, kind="LABEL_ADDED", severity="blocking",
                detail=f"\\label{{{k}}} added during polish.",
            ))
        for k in diff.labels_removed:
            violations.append(Violation(
                section=section, kind="LABEL_REMOVED", severity="blocking",
                detail=f"\\label{{{k}}} removed during polish.",
            ))

    diff.equation_count_before = count_equation_envs(before)
    diff.equation_count_after = count_equation_envs(after)
    if diff.equation_count_before != diff.equation_count_after:
        violations.append(Violation(
            section=section, kind="EQUATION_COUNT_CHANGED", severity="blocking",
            detail=(
                f"Equation env counts changed: before={diff.equation_count_before}, "
                f"after={diff.equation_count_after}. Polish cannot add, drop, or "
                f"demote equations between starred/unstarred forms."
            ),
        ))

    diff.algorithm_count_before = count_algorithms(before)
    diff.algorithm_count_after = count_algorithms(after)
    if diff.algorithm_count_before != diff.algorithm_count_after:
        violations.append(Violation(
            section=section, kind="ALGORITHM_COUNT_CHANGED", severity="blocking",
            detail=(
                f"Algorithm env count changed: before={diff.algorithm_count_before}, "
                f"after={diff.algorithm_count_after}."
            ),
        ))

    return diff, violations


def run(args: argparse.Namespace) -> dict:
    section_diffs: list[SectionDiff] = []
    all_violations: list[Violation] = []
    missing_pairs: list[str] = []

    for fname in SECTION_FILES:
        before = os.path.join(args.before_dir, fname)
        after = os.path.join(args.after_dir, fname)
        if not os.path.exists(before) or not os.path.exists(after):
            missing_pairs.append(fname)
            continue
        sd, vs = diff_section(
            section=fname,
            before_path=before,
            after_path=after,
            allow_equation_relabel=args.allow_equation_relabel,
        )
        section_diffs.append(sd)
        all_violations.extend(vs)

    blocking = [v for v in all_violations if v.severity == "blocking"]
    warnings = [v for v in all_violations if v.severity == "warning"]

    summary = {
        "sections_compared": len(section_diffs),
        "missing_pairs": missing_pairs,
        "violation_count": len(all_violations),
        "blocking_count": len(blocking),
        "warning_count": len(warnings),
        "violations_by_kind": {},
    }
    for v in all_violations:
        summary["violations_by_kind"][v.kind] = summary["violations_by_kind"].get(v.kind, 0) + 1

    payload = {
        "tool": "polish_diff",
        "before_dir": args.before_dir,
        "after_dir": args.after_dir,
        "summary": summary,
        "section_diffs": [asdict(d) for d in section_diffs],
        "violations": [asdict(v) for v in all_violations],
        "pass": len(blocking) == 0 and not missing_pairs,
    }
    return payload


def _summary_stderr(payload: dict) -> None:
    s = payload["summary"]
    if payload["pass"]:
        print(
            f"[polish_diff] PASS  sections={s['sections_compared']} "
            f"warnings={s['warning_count']}",
            file=sys.stderr,
        )
        return
    print(
        f"[polish_diff] FAIL  blocking={s['blocking_count']} warnings={s['warning_count']} "
        f"missing_pairs={s['missing_pairs']}",
        file=sys.stderr,
    )
    for v in payload["violations"][:15]:
        print(f"  - [{v['severity']}] {v['kind']} @ {v['section']}: {v['detail']}", file=sys.stderr)
    extra = payload["summary"]["violation_count"] - 15
    if extra > 0:
        print(f"  (+ {extra} more — see JSON report)", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Polish-diff verifier (Step 5).")
    p.add_argument("--before-dir", required=True, help="Path to step4_draft_v{N}/ (revise output).")
    p.add_argument("--after-dir", required=True, help="Path to step5_polished/ (polish output).")
    p.add_argument(
        "--allow-equation-relabel",
        action="store_true",
        help="Demote LABEL_ADDED/LABEL_REMOVED to warnings when label counts match.",
    )
    p.add_argument("--output", help="Optional path to write the JSON report.")
    args = p.parse_args(argv)

    payload = run(args)
    serialized = json.dumps(payload, indent=2, ensure_ascii=False)
    print(serialized)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(serialized)
    _summary_stderr(payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
