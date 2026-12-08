#!/usr/bin/env python3
"""Blueprint drift guard for the Journal Writing Agent pipeline.

Checkpoint 1 is the moment a human user declares the blueprint + preprocess
artifacts to be the single ground truth. Every downstream sub-skill (draft,
review, revise, polish, finalize) reasons *about* those files but must not
silently tolerate edits made to them afterwards — doing so breaks the contract
that "blueprint-approved-by-the-human == ground truth" and causes downstream
work to drift without anyone noticing.

This module supports two operations:

* ``freeze`` — called by the meta-skill when the user approves Checkpoint 1.
  Computes sha256 + size + mtime of ``step1_blueprint.md`` and every file in
  ``step1_preprocess/`` (excluding the marker itself), and writes the snapshot
  to ``step1_preprocess/_frozen.json``.

* ``check`` — called by every downstream sub-skill at the start of its input
  verification phase. Recomputes the hashes and compares against the marker.
  Exits non-zero on drift so calling shell scripts can halt the pipeline.

The marker is stored inside ``step1_preprocess/`` (not the session root) so it
travels with the files it is guarding; if the preprocess directory is moved or
copied, the marker moves too.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

FROZEN_FILENAME = "_frozen.json"
PREPROCESS_DIR = "step1_preprocess"
BLUEPRINT_FILE = "step1_blueprint.md"


def _sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _collect_files(session_path: Path) -> list[Path]:
    """Return the set of paths whose state defines 'the approved blueprint'.

    That is: step1_blueprint.md itself, plus every file directly under
    step1_preprocess/ except the frozen marker.  Subdirectories inside
    step1_preprocess/ (e.g. copies of source PDFs) are included too — anything
    the user approved as part of the ground truth should be frozen.
    """
    files: list[Path] = []
    blueprint = session_path / BLUEPRINT_FILE
    if blueprint.exists():
        files.append(blueprint)
    preprocess = session_path / PREPROCESS_DIR
    if preprocess.is_dir():
        for p in sorted(preprocess.rglob("*")):
            if p.is_dir():
                continue
            if p.name == FROZEN_FILENAME:
                continue
            files.append(p)
    return files


def freeze(
    session_path: Path,
    approval_text: str,
    review_round: int = 0,
) -> dict:
    """Snapshot the approved blueprint state and return the marker payload."""
    session_path = session_path.resolve()
    files = _collect_files(session_path)
    if not files:
        raise FileNotFoundError(
            f"Nothing to freeze: {session_path} has neither "
            f"{BLUEPRINT_FILE} nor {PREPROCESS_DIR}/."
        )

    blueprint_path = session_path / BLUEPRINT_FILE
    blueprint_sha = _sha256_of(blueprint_path) if blueprint_path.exists() else None

    entries = []
    for path in files:
        rel = path.relative_to(session_path).as_posix()
        stat = path.stat()
        entries.append(
            {
                "path": rel,
                "sha256": _sha256_of(path),
                "size": stat.st_size,
                "mtime": stat.st_mtime,
            }
        )

    payload = {
        "frozen_at": datetime.now(timezone.utc).astimezone().isoformat(
            timespec="seconds"
        ),
        "approval_text": approval_text,
        "review_round_at_freeze": review_round,
        "blueprint_sha256": blueprint_sha,
        "marker_version": 1,
        "files": entries,
    }

    marker = session_path / PREPROCESS_DIR / FROZEN_FILENAME
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return payload


def check(session_path: Path) -> dict:
    """Compare the current filesystem state against the frozen marker.

    Returns a report dict with ``status`` ∈ {clean, drift_detected,
    no_frozen_marker} plus per-file drift details.
    """
    session_path = session_path.resolve()
    marker = session_path / PREPROCESS_DIR / FROZEN_FILENAME
    if not marker.exists():
        return {
            "status": "no_frozen_marker",
            "session_path": str(session_path),
            "message": (
                "No _frozen.json found under step1_preprocess/. Either "
                "Checkpoint 1 was never approved for this session, or the "
                "session was created before the drift-guard existed. Re-run "
                "/journal step 1 and approve Checkpoint 1 to establish the "
                "baseline before proceeding with downstream work."
            ),
            "drift": [],
            "missing": [],
        }

    frozen = json.loads(marker.read_text(encoding="utf-8"))
    drift: list[dict] = []
    missing: list[str] = []
    for entry in frozen.get("files", []):
        rel = entry["path"]
        abs_path = session_path / rel
        if not abs_path.exists():
            missing.append(rel)
            continue
        cur_hash = _sha256_of(abs_path)
        if cur_hash != entry.get("sha256"):
            stat = abs_path.stat()
            drift.append(
                {
                    "path": rel,
                    "frozen_mtime": entry.get("mtime"),
                    "current_mtime": stat.st_mtime,
                    "frozen_size": entry.get("size"),
                    "current_size": stat.st_size,
                    "frozen_sha256": entry.get("sha256"),
                    "current_sha256": cur_hash,
                }
            )

    status = "clean" if not drift and not missing else "drift_detected"
    return {
        "status": status,
        "session_path": str(session_path),
        "frozen_at": frozen.get("frozen_at"),
        "approval_text": frozen.get("approval_text"),
        "drift": drift,
        "missing": missing,
    }


def _format_human(report: dict) -> str:
    status = report["status"]
    if status == "clean":
        return (
            "[blueprint drift guard] clean — frozen at "
            f"{report['frozen_at']}; no preprocess or blueprint file has "
            "changed since Checkpoint 1 approval."
        )
    if status == "no_frozen_marker":
        return (
            "[blueprint drift guard] WARNING: no _frozen.json found.\n"
            f"  {report['message']}"
        )
    lines = [
        "[blueprint drift guard] DRIFT DETECTED — downstream step halted.",
        f"  Frozen at:  {report.get('frozen_at')}",
        f"  Approval:   {report.get('approval_text')}",
        "",
        "The blueprint and/or its preprocess sources are the single ground",
        "truth for every downstream sub-skill. Edits made after Checkpoint 1",
        "invalidate that contract: the draft, review findings, revisions, and",
        "polished prose will all reference the pre-edit version of facts.",
        "",
    ]
    for item in report.get("drift", []):
        f_m = item["frozen_mtime"]
        c_m = item["current_mtime"]
        lines.append(f"  Modified:   {item['path']}")
        lines.append(
            f"              size {item['frozen_size']} -> "
            f"{item['current_size']}, mtime {f_m:.0f} -> {c_m:.0f}"
        )
    for path in report.get("missing", []):
        lines.append(f"  Deleted:    {path}")
    lines.extend(
        [
            "",
            "How to resolve:",
            "  * If the edit was intentional (e.g., you caught an error in",
            "    the blueprint), re-run /journal step 1 and re-approve",
            "    Checkpoint 1. This refreshes _frozen.json and warns you if",
            "    downstream artifacts (draft, reviews, polish) are now stale.",
            "  * If the edit was accidental, restore the file from git:",
            "      git checkout -- <path>",
            "  * Do not proceed by bypassing this check — silently accepting",
            "    drift is the failure mode this guard exists to prevent.",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Freeze or verify the Checkpoint 1 blueprint snapshot for a "
            "journal session."
        )
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_freeze = sub.add_parser(
        "freeze",
        help="Write _frozen.json after CP1 approval.",
    )
    p_freeze.add_argument("--session-path", required=True, type=Path)
    p_freeze.add_argument(
        "--approval-text",
        required=True,
        help="Literal user input that approved CP1 (e.g., 'approved', '通過').",
    )
    p_freeze.add_argument("--review-round", type=int, default=0)

    p_check = sub.add_parser(
        "check",
        help="Verify no preprocess files have changed since CP1 approval.",
    )
    p_check.add_argument("--session-path", required=True, type=Path)
    p_check.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON (for programmatic callers).",
    )
    p_check.add_argument(
        "--warn-only",
        action="store_true",
        help=(
            "Exit 0 even on drift; prints the report but does not halt. Use "
            "only for diagnostics — regular sub-skill calls must not pass "
            "this."
        ),
    )

    args = parser.parse_args(argv)

    if args.command == "freeze":
        try:
            payload = freeze(
                args.session_path,
                approval_text=args.approval_text,
                review_round=args.review_round,
            )
        except FileNotFoundError as e:
            sys.stderr.write(f"[blueprint drift guard] {e}\n")
            return 3
        print(
            f"[blueprint drift guard] froze {len(payload['files'])} files at "
            f"{payload['frozen_at']}"
        )
        return 0

    # check
    try:
        report = check(args.session_path)
    except Exception as e:  # noqa: BLE001
        sys.stderr.write(f"[blueprint drift guard] unexpected error: {e}\n")
        return 3

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(_format_human(report))

    if report["status"] == "clean":
        return 0
    if report["status"] == "no_frozen_marker":
        return 2
    return 0 if args.warn_only else 1


if __name__ == "__main__":
    sys.exit(main())
