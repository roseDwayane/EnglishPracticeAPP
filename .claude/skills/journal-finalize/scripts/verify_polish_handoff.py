#!/usr/bin/env python3
"""Polish handoff verifier for Journal Finalize (Phase 6a.5).

Closes the contract that journal-polish wrote at Phase 5d.6:

  - _polish_lock.json declares input_dir_sha (SHA-256 of the concatenated
    revise input section files in 01..06 order). Finalize re-hashes the
    current revise dir and refuses stale polish output if the SHA differs
    — i.e., somebody re-ran revise after polish locked.

  - _polish_lock.json declares output_files; we verify each exists on
    disk inside step5_polished/.

  - _polish_diff_report.json (also from polish) records semantic-preservation
    violations. Any blocking violation surviving into finalize is a contract
    breach polish chose to ship; finalize must surface it.

  - _pass_b_issues.json (from revise step4_draft_v{N+1}/) lists
    tier1_gap / cite_gap / structure_proposal items the user deferred at
    CP2. These should appear in final_check_report.md so the human
    submitting the paper sees them one last time.

The script is read-only: it inspects artifacts and writes a JSON summary.
The calling SKILL turns the summary into block / warn / pass-through
decisions.

Exit codes:
  0  pass — handoff intact (lock present, sha matches, no blocking polish_diff
     violations, no missing output files)
  1  warn — lock present but soft issues (pass_b items pending, polish_diff
     warnings, or polish lock missing entirely on legacy session)
  2  block — sha mismatch, missing output files, or surviving blocking
     polish_diff violations
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path


REVISE_SECTION_FILES = [
    "01_introduction.tex",
    "02_related_work.tex",
    "03_methods.tex",
    "04_results.tex",
    "05_discussion.tex",
    "06_conclusion.tex",
]


def _sha256_concat(dir_path: Path, filenames: list[str]) -> tuple[str, list[str]]:
    """Return (sha256_hex, missing_files). Concatenates files in given order
    and hashes the bytes. Files are joined with a single 0x1F separator so
    re-ordering or splitting produces a different hash."""
    h = hashlib.sha256()
    missing: list[str] = []
    for i, name in enumerate(filenames):
        p = dir_path / name
        if not p.exists():
            missing.append(name)
            continue
        if i > 0:
            h.update(b"\x1f")
        h.update(p.read_bytes())
    return h.hexdigest(), missing


def _load_json(path: Path) -> dict | None:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"_parse_error": str(exc)}


def _summarize_pass_b(pass_b: dict | None) -> dict:
    """_pass_b_issues.json from revise step4_draft_v{N+1}/."""
    if not pass_b:
        return {
            "present": False,
            "tier1_gap": 0,
            "cite_gap": 0,
            "structure_proposal": 0,
            "passb_disagreement": 0,
            "items": [],
        }
    items = pass_b.get("issues") or pass_b.get("items") or []
    by_kind: dict[str, int] = {}
    surfaced: list[dict] = []
    for it in items:
        kind = it.get("kind") or it.get("type") or "unknown"
        by_kind[kind] = by_kind.get(kind, 0) + 1
        surfaced.append({
            "kind": kind,
            "section": it.get("section", ""),
            "subsection_id": it.get("subsection_id", ""),
            "summary": it.get("missing_fact")
                       or it.get("claim_being_supported")
                       or it.get("rationale")
                       or it.get("detail", ""),
        })
    return {
        "present": True,
        "tier1_gap": by_kind.get("tier1_gap", 0),
        "cite_gap": by_kind.get("cite_gap", 0),
        "structure_proposal": by_kind.get("structure_proposal", 0),
        "passb_disagreement": by_kind.get("passb_disagreement", 0),
        "by_kind": by_kind,
        "items": surfaced,
    }


def _summarize_polish_diff(diff: dict | None) -> dict:
    """_polish_diff_report.json from journal-polish/scripts/polish_diff.py."""
    if not diff:
        return {"present": False, "blocking": 0, "warning": 0, "missing_pairs": []}
    summary = diff.get("summary", {})
    blocking_violations = [
        {"section": v.get("section", ""), "kind": v.get("kind", ""), "detail": v.get("detail", "")}
        for v in diff.get("violations", [])
        if v.get("severity") == "blocking"
    ]
    return {
        "present": True,
        "pass": diff.get("pass", False),
        "blocking": summary.get("blocking_count", len(blocking_violations)),
        "warning": summary.get("warning_count", 0),
        "missing_pairs": summary.get("missing_pairs", []),
        "by_kind": summary.get("violations_by_kind", {}),
        "blocking_violations": blocking_violations[:25],
    }


def _summarize_polish_lock(
    lock: dict | None,
    polished_dir: Path,
    revised_dir: Path | None,
) -> dict:
    """Re-hash revised_dir against the lock's input_dir_sha and verify
    declared output_files exist on disk."""
    if not lock:
        return {
            "present": False,
            "sha_match": None,
            "missing_output_files": [],
            "checks_passed": {},
            "outstanding_issues": {},
        }
    if "_parse_error" in lock:
        return {
            "present": False,
            "parse_error": lock["_parse_error"],
            "sha_match": None,
        }

    declared_sha = lock.get("input_dir_sha", "")
    declared_outputs = lock.get("output_files", [])

    # Rehash if revised_dir is provided
    sha_match: bool | None = None
    recomputed_sha = ""
    sha_missing_files: list[str] = []
    if revised_dir is not None and revised_dir.exists():
        recomputed_sha, sha_missing_files = _sha256_concat(
            revised_dir, REVISE_SECTION_FILES
        )
        sha_match = (recomputed_sha == declared_sha) if declared_sha else None

    # Verify declared outputs exist on disk
    missing_outputs = [
        name for name in declared_outputs
        if not (polished_dir / name).exists()
    ]

    return {
        "present": True,
        "tool": lock.get("tool"),
        "version": lock.get("version"),
        "locked_at": lock.get("locked_at"),
        "input_dir": lock.get("input_dir"),
        "declared_input_dir_sha": declared_sha,
        "recomputed_input_dir_sha": recomputed_sha,
        "sha_match": sha_match,
        "sha_missing_files": sha_missing_files,
        "declared_output_files": declared_outputs,
        "missing_output_files": missing_outputs,
        "checks_passed": lock.get("checks_passed", {}),
        "outstanding_issues": lock.get("outstanding_issues", {}),
    }


def verify(polished_dir: Path, revised_dir: Path | None) -> dict:
    polish_lock = _load_json(polished_dir / "_polish_lock.json")
    polish_diff = _load_json(polished_dir / "_polish_diff_report.json")
    pass_b = (
        _load_json(revised_dir / "_pass_b_issues.json") if revised_dir else None
    )

    lock_summary = _summarize_polish_lock(polish_lock, polished_dir, revised_dir)
    diff_summary = _summarize_polish_diff(polish_diff)
    pass_b_summary = _summarize_pass_b(pass_b)

    # Decide gate:
    #   block: sha mismatch (definitive evidence revise was re-run after lock),
    #          missing declared output files (something deleted), or surviving
    #          blocking polish_diff violations.
    #   warn:  lock missing entirely (legacy session) OR pass_b deferred items
    #          OR polish_diff warnings.
    #   pass:  lock present, sha matches, no missing outputs, no blocking diff.
    blocking_reasons: list[str] = []
    warn_reasons: list[str] = []

    if lock_summary["present"]:
        if lock_summary["sha_match"] is False:
            blocking_reasons.append(
                f"input_dir_sha mismatch — revise input changed since polish locked "
                f"(declared={lock_summary['declared_input_dir_sha'][:12]}…, "
                f"recomputed={lock_summary['recomputed_input_dir_sha'][:12]}…). "
                f"Re-run /journal polish before finalize."
            )
        elif lock_summary["sha_match"] is None and revised_dir is not None:
            warn_reasons.append(
                "polish lock present but SHA could not be recomputed — "
                "revise input section files missing in step4_draft_v*/."
            )
        if lock_summary["missing_output_files"]:
            blocking_reasons.append(
                f"polish lock declares output_files missing on disk: "
                f"{lock_summary['missing_output_files']}"
            )
    else:
        warn_reasons.append(
            "no _polish_lock.json found in step5_polished/ — legacy session; "
            "handoff contract was not enforced. Proceed at user discretion."
        )

    if diff_summary["present"] and diff_summary["blocking"] > 0:
        blocking_reasons.append(
            f"_polish_diff_report.json has {diff_summary['blocking']} blocking "
            f"semantic-preservation violation(s) carried over from polish."
        )
    elif diff_summary["present"] and diff_summary["warning"] > 0:
        warn_reasons.append(
            f"_polish_diff_report.json has {diff_summary['warning']} "
            f"semantic-preservation warning(s) — review before submission."
        )

    if pass_b_summary["present"]:
        deferred = (
            pass_b_summary["tier1_gap"]
            + pass_b_summary["cite_gap"]
            + pass_b_summary["structure_proposal"]
        )
        if deferred > 0:
            warn_reasons.append(
                f"_pass_b_issues.json carries {deferred} deferred item(s) from "
                f"revise (tier1_gap={pass_b_summary['tier1_gap']}, "
                f"cite_gap={pass_b_summary['cite_gap']}, "
                f"structure_proposal={pass_b_summary['structure_proposal']})."
            )

    if blocking_reasons:
        verdict = "block"
    elif warn_reasons:
        verdict = "warn"
    else:
        verdict = "pass"

    return {
        "tool": "verify_polish_handoff",
        "timestamp": datetime.now().isoformat(),
        "polished_dir": str(polished_dir),
        "revised_dir": str(revised_dir) if revised_dir else "",
        "verdict": verdict,
        "blocking_reasons": blocking_reasons,
        "warn_reasons": warn_reasons,
        "polish_lock": lock_summary,
        "polish_diff": diff_summary,
        "pass_b_issues": pass_b_summary,
    }


def _print_summary(payload: dict) -> None:
    v = payload["verdict"]
    icon = {"pass": "✓", "warn": "⚠", "block": "✗"}.get(v, "?")
    print(f"[verify_polish_handoff] {icon} {v.upper()}", file=sys.stderr)
    for r in payload["blocking_reasons"]:
        print(f"  ✗ {r}", file=sys.stderr)
    for r in payload["warn_reasons"]:
        print(f"  ⚠ {r}", file=sys.stderr)
    lock = payload["polish_lock"]
    if lock.get("present"):
        sha_status = (
            "match" if lock.get("sha_match") is True
            else "MISMATCH" if lock.get("sha_match") is False
            else "n/a"
        )
        print(
            f"  lock: locked_at={lock.get('locked_at', '?')}  sha={sha_status}",
            file=sys.stderr,
        )
    diff = payload["polish_diff"]
    if diff.get("present"):
        print(
            f"  polish_diff: blocking={diff['blocking']}  warning={diff['warning']}",
            file=sys.stderr,
        )
    pb = payload["pass_b_issues"]
    if pb.get("present"):
        print(
            f"  pass_b: tier1_gap={pb['tier1_gap']}  cite_gap={pb['cite_gap']}  "
            f"structure_proposal={pb['structure_proposal']}",
            file=sys.stderr,
        )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify polish→finalize handoff.")
    ap.add_argument("--polished-dir", required=True, help="step5_polished/")
    ap.add_argument(
        "--revised-dir", default="",
        help="step4_draft_v{latest}/ — needed to re-hash and verify input_dir_sha.",
    )
    ap.add_argument("--output", required=True, help="JSON output path.")
    ap.add_argument(
        "--strict", action="store_true",
        help="Treat warn verdict as failure (exit 1) — useful in CI.",
    )
    args = ap.parse_args(argv)

    polished_dir = Path(args.polished_dir)
    if not polished_dir.exists():
        print(f"ERROR: polished dir not found: {polished_dir}", file=sys.stderr)
        return 2
    revised_dir = Path(args.revised_dir) if args.revised_dir else None

    payload = verify(polished_dir, revised_dir)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    _print_summary(payload)
    print(f"Output: {out}", file=sys.stderr)

    if payload["verdict"] == "block":
        return 2
    if payload["verdict"] == "warn" and args.strict:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
