#!/usr/bin/env python3
"""
Cascade Finder (journal-revise Phase 2c helper)

Given a query string — a number, citation key, symbol, or phrase — find
every occurrence across the draft .tex files and the preprocess ground
truth (.md/.yaml/.yml/.json). This lets the revising agent quickly
discover whether a fix in one section ripples into others that weren't
explicitly flagged.

Why this exists
---------------
The SKILL's Phase 2c ("cross-section ripple effects") tells the agent to
search for claims that appear elsewhere after a fix. Doing that by hand
is tedious and error-prone; this script centralises it so every cascade
check uses the same match logic.

Usage
-----
    python find_cascade.py \
        --query 45 \
        --draft-dir Journal/.../step4_draft_v2 \
        --preprocess-dir Journal/.../step1_preprocess \
        --bib-file Journal/.../references.bib

    python find_cascade.py \
        --query "\\cite{Smith2024}" \
        --draft-dir Journal/.../step4_draft_v2

The --query is interpreted as a substring by default. Pass --regex to
use Python regex semantics (useful for "0\\.8[0-9]" etc.).
"""

import argparse
import json
import re
import sys
from pathlib import Path


def iter_target_files(
    draft_dir: Path,
    preprocess_dir: Path | None,
    bib_file: Path | None,
    extra_paths: list[Path],
):
    """Yield (role, path) pairs for every file the query should search."""
    if draft_dir.exists():
        for f in sorted(draft_dir.glob("*.tex")):
            yield "draft", f
    if preprocess_dir and preprocess_dir.exists():
        for pattern in ("*.md", "*.yaml", "*.yml", "*.json"):
            for f in sorted(preprocess_dir.rglob(pattern)):
                yield "preprocess", f
    if bib_file and bib_file.exists():
        yield "bib", bib_file
    for extra in extra_paths:
        if not extra.exists():
            continue
        if extra.is_dir():
            for pattern in ("*.md", "*.yaml", "*.yml", "*.json", "*.tex"):
                for f in sorted(extra.rglob(pattern)):
                    yield "extra", f
        else:
            yield "extra", extra


def search_file(path: Path, pattern: re.Pattern) -> list[dict]:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    hits: list[dict] = []
    for line_no, line in enumerate(text.split("\n"), 1):
        for m in pattern.finditer(line):
            hits.append({
                "line": line_no,
                "column": m.start() + 1,
                "match": m.group(0),
                "context": line.strip(),
            })
    return hits


def main():
    ap = argparse.ArgumentParser(description="Find cross-section cascades for a revision query")
    ap.add_argument("--query", required=True, help="Substring or regex to locate")
    ap.add_argument("--regex", action="store_true", help="Treat --query as a regex (default: literal substring)")
    ap.add_argument("--draft-dir", required=True, help="Draft directory containing .tex files")
    ap.add_argument("--preprocess-dir", default="", help="step1_preprocess/ path")
    ap.add_argument("--bib-file", default="", help="references.bib path")
    ap.add_argument("--extra-paths", default="", help="Comma-separated additional files/dirs to search")
    ap.add_argument("--output", default="", help="Optional JSON output path (defaults to stdout summary)")
    args = ap.parse_args()

    draft_dir = Path(args.draft_dir)
    if not draft_dir.exists():
        print(f"ERROR: draft-dir not found: {draft_dir}", file=sys.stderr)
        sys.exit(1)

    preprocess_dir = Path(args.preprocess_dir) if args.preprocess_dir else None
    bib_file = Path(args.bib_file) if args.bib_file else None
    extra_paths = [Path(p.strip()) for p in args.extra_paths.split(",") if p.strip()]

    pattern_str = args.query if args.regex else re.escape(args.query)
    try:
        pattern = re.compile(pattern_str)
    except re.error as e:
        print(f"ERROR: invalid regex: {e}", file=sys.stderr)
        sys.exit(1)

    results_by_file: list[dict] = []
    total_hits = 0
    for role, path in iter_target_files(draft_dir, preprocess_dir, bib_file, extra_paths):
        hits = search_file(path, pattern)
        if not hits:
            continue
        total_hits += len(hits)
        results_by_file.append({
            "role": role,
            "path": str(path),
            "hit_count": len(hits),
            "hits": hits,
        })

    report = {
        "query": args.query,
        "regex": args.regex,
        "total_hits": total_hits,
        "files_with_hits": len(results_by_file),
        "results": results_by_file,
    }

    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Cascade report written to {out}", file=sys.stderr)

    # Human-readable summary to stdout regardless of --output.
    print(f"Query: {args.query!r}  (regex={args.regex})")
    print(f"Total hits: {total_hits} across {len(results_by_file)} files\n")
    for r in results_by_file:
        print(f"[{r['role']}] {r['path']}  ({r['hit_count']} hits)")
        for h in r["hits"][:10]:
            ctx = h["context"]
            if len(ctx) > 120:
                ctx = ctx[:117] + "..."
            print(f"  L{h['line']}:{h['column']}  {ctx}")
        if r["hit_count"] > 10:
            print(f"  ... {r['hit_count'] - 10} more")
        print()

    # Exit 0 always — this is a discovery tool, not a gate.


if __name__ == "__main__":
    main()
