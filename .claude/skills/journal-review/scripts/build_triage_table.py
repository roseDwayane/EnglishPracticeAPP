#!/usr/bin/env python3
"""Build a human-readable Markdown triage table from step3_review_r{N}.json.

Used at CP2 to present the unified review (auto + AI + human flags) to the
user in a consistent format across rounds. Both journal-review (when handing
off to the user at CP2) and journal-revise (when starting triage) can call
this script to render the same table.

The output groups flags first by section file (so the user can scan by where
edits will land in the manuscript) and within each section sorts by severity
(critical -> major -> minor) and origin (auto -> AI -> human) for stable
visual order. Each row carries the data revise needs to act on without
re-reading the JSON: id, severity, origin, type, location, quote, instruction.

Usage:
    python build_triage_table.py \\
        --input step3_review_r1.json \\
        --output step3_review_r1_triage.md
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


SEVERITY_ORDER = {"critical": 0, "major": 1, "minor": 2}
ORIGIN_ORDER = {
    "automated_hard_check": 0,
    "ai_semantic_review": 1,
    "human": 2,
}
ORIGIN_LABEL = {
    "automated_hard_check": "AUTO",
    "ai_semantic_review": "AI",
    "human": "HUMAN",
}
SEVERITY_LABEL = {
    "critical": "CRITICAL",
    "major": "MAJOR",
    "minor": "MINOR",
}


def md_escape(text: str) -> str:
    """Escape characters that would break markdown table cells."""
    if text is None:
        return ""
    s = str(text)
    s = s.replace("|", "\\|").replace("\n", " ").replace("\r", " ")
    s = s.replace("`", "\\`")
    return s.strip()


def truncate(text: str, limit: int) -> str:
    s = md_escape(text)
    if len(s) <= limit:
        return s
    return s[: limit - 1] + "\u2026"


def location_str(flag: dict[str, Any]) -> str:
    loc = flag.get("location") or {}
    parts = []
    if loc.get("section"):
        parts.append(f"\u00a7{loc['section']}")
    if loc.get("paragraph"):
        parts.append(f"p{loc['paragraph']}")
    if loc.get("line"):
        parts.append(f"L{loc['line']}")
    return ", ".join(parts) if parts else "\u2014"


def sort_key(flag: dict[str, Any]) -> tuple:
    sev = SEVERITY_ORDER.get((flag.get("severity") or "").lower(), 9)
    origin = ORIGIN_ORDER.get(flag.get("origin") or "", 9)
    fid = flag.get("id") or ""
    return (sev, origin, fid)


def render_section_header(file: str, flags_in_section: list[dict[str, Any]]) -> str:
    by_sev = defaultdict(int)
    for f in flags_in_section:
        by_sev[(f.get("severity") or "minor").lower()] += 1
    parts = []
    for sev in ("critical", "major", "minor"):
        if by_sev.get(sev):
            parts.append(f"{by_sev[sev]} {sev}")
    suffix = f" ({', '.join(parts)})" if parts else ""
    return f"## {file}{suffix}\n"


def render_flag_row(flag: dict[str, Any]) -> str:
    fid = md_escape(flag.get("id", "?"))
    severity = SEVERITY_LABEL.get((flag.get("severity") or "").lower(), "?")
    origin = ORIGIN_LABEL.get(flag.get("origin") or "", "?")
    ftype = md_escape(flag.get("type", "?"))
    loc = md_escape(location_str(flag))
    quote = truncate(flag.get("quote") or "", 120)
    instr = truncate(flag.get("instruction") or "", 200)
    decision = md_escape(flag.get("default_decision") or "open")
    needs_resolution = flag.get("_needs_resolution") or []
    decision_cell = decision
    if needs_resolution:
        decision_cell += f" [!] needs:{','.join(needs_resolution)}"
    # human reviewer attribution
    if flag.get("origin") == "human":
        meta = flag.get("human_metadata") or {}
        reviewer = meta.get("reviewer_name") or meta.get("reviewer_role") or "human"
        instr = f"_[{md_escape(reviewer)}]_ {instr}"
    return (
        f"| {fid} | {severity} | {origin} | {ftype} | {loc} | "
        f"{quote} | {instr} | {decision_cell} |"
    )


def render_table(flags: list[dict[str, Any]]) -> str:
    header = (
        "| ID | Severity | Origin | Type | Location | Quote | Instruction | Default |\n"
        "|----|----------|--------|------|----------|-------|-------------|---------|"
    )
    rows = [render_flag_row(f) for f in sorted(flags, key=sort_key)]
    return "\n".join([header, *rows])


def render_summary(review: dict[str, Any]) -> str:
    summary = review.get("summary") or {}
    total = summary.get("total_flags", len(review.get("flags") or []))
    by_sev = summary.get("by_severity") or {}
    by_origin = summary.get("by_origin") or {}
    by_type = summary.get("by_type") or {}

    lines = [
        f"# Review Triage \u2014 round {review.get('review_round', '?')}",
        "",
        f"**Mode**: `{review.get('mode', 'unknown')}`  ",
        f"**Generated**: `{review.get('timestamp', '')}`  ",
        f"**Total flags**: **{total}**",
        "",
        "### Severity breakdown",
        "",
    ]
    for sev in ("critical", "major", "minor"):
        if by_sev.get(sev):
            lines.append(f"- **{sev}**: {by_sev[sev]}")
    lines += ["", "### Origin breakdown", ""]
    for origin in ("automated_hard_check", "ai_semantic_review", "human"):
        if by_origin.get(origin):
            label = ORIGIN_LABEL[origin]
            lines.append(f"- **{label}** (`{origin}`): {by_origin[origin]}")
    if by_type:
        lines += ["", "### Type breakdown", ""]
        for t, n in sorted(by_type.items(), key=lambda kv: -kv[1]):
            lines.append(f"- `{t}`: {n}")
    sections_clean = summary.get("sections_clean") or []
    sections_flagged = summary.get("sections_flagged") or []
    if sections_clean or sections_flagged:
        lines += ["", "### Section status", ""]
        if sections_clean:
            lines.append(f"- **Clean**: {', '.join(sections_clean)}")
        if sections_flagged:
            lines.append(f"- **Flagged**: {', '.join(sections_flagged)}")
    return "\n".join(lines)


def render_critical_callout(flags: list[dict[str, Any]]) -> str:
    crits = [f for f in flags if (f.get("severity") or "").lower() == "critical"]
    if not crits:
        return ""
    lines = ["", "## Critical issues (read these first)", ""]
    for f in sorted(crits, key=sort_key)[:10]:
        loc = location_str(f)
        origin = ORIGIN_LABEL.get(f.get("origin") or "", "?")
        ftype = f.get("type", "?")
        quote = truncate(f.get("quote") or "", 200)
        instr = truncate(f.get("instruction") or "", 300)
        lines += [
            f"### {f.get('id', '?')} \u2014 {ftype} ({origin})",
            "",
            f"- **Location**: `{f.get('location', {}).get('file', '?')}` {loc}",
            f"- **Quote**: > {quote}",
            f"- **Fix**: {instr}",
            "",
        ]
    return "\n".join(lines)


def render_legend() -> str:
    return "\n".join([
        "",
        "## Legend",
        "",
        "- **Origin** \u2014 `AUTO` from `scripts/hard_checks.py` or `scripts/check_blueprint_consumption.py` "
        "(deterministic), `AI` from the LLM during semantic/adversarial review (judgment), `HUMAN` from "
        "`scripts/ingest_human_review.py` (advisor / co-author / peer reviewer).",
        "- **Default** \u2014 what CP2 triage assumes if you don't act. `open` = pending decision; `accept` = "
        "pre-marked accepted (still overridable). Human flags default to `accept` because the human is the source of truth.",
        "- **\u26a0\ufe0f needs:...** \u2014 fields that the ingest script could not resolve and the LLM resolution "
        "pass should fill in before merging. If you see this in the final triage table, the resolver was skipped.",
        "",
        "## Triage actions",
        "",
        "- `accept` \u2014 apply the fix (the default for human flags).",
        "- `dismiss` \u2014 false positive; recorded in `_dismissal_registry.json` so it doesn't re-surface next round.",
        "- `override` \u2014 take a different action than the `instruction` recommends; provide the override text.",
        "",
    ])


def build_table(review: dict[str, Any]) -> str:
    flags = review.get("flags") or []
    if not flags:
        return render_summary(review) + "\n\n_No flags raised in this round._\n"

    by_file: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in flags:
        file = (f.get("location") or {}).get("file") or "(unspecified)"
        by_file[file].append(f)

    parts = [render_summary(review)]
    parts.append(render_critical_callout(flags))
    parts.append("")
    parts.append("## Flags by section")
    parts.append("")
    for file in sorted(by_file.keys()):
        parts.append(render_section_header(file, by_file[file]))
        parts.append(render_table(by_file[file]))
        parts.append("")
    parts.append(render_legend())
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="step3_review_r{N}.json")
    parser.add_argument("--output", required=True, type=Path, help="markdown output path")
    args = parser.parse_args()

    if not args.input.exists():
        print(f"ERROR: input file not found: {args.input}", file=sys.stderr)
        return 1
    try:
        review = json.loads(args.input.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"ERROR: cannot parse {args.input}: {e}", file=sys.stderr)
        return 1

    md = build_table(review)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(md, encoding="utf-8")
    print(f"Wrote triage table: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
