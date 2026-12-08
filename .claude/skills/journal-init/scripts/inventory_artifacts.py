#!/usr/bin/env python3
"""Inventory upstream Research + Algorithm artifacts for journal-init.

Schema v1.0 — structured entries with consumed_by[], content_hash, health blocks.

Scans the given session folders, reports which expected artifacts exist, runs
optional deep content checks (bib parse, figure_catalog parse, full_text vs
bib coverage cross-check, architecture_spec sanity), and detects whether an
existing manuscript draft is present (import_mode).

Outputs a JSON structure that the journal-init skill composes into
step0_session_config.json.

Usage:
    python inventory_artifacts.py \\
        --research-session 0_Research/ \\
        --algorithm-session Algorithm/20260104_multimodal-social-interaction/ \\
        --figures-dir 8_Manuscript/figures/ \\
        --project-root . \\
        --deep-check \\
        --detect-import \\
        --output /tmp/journal_inventory.json

Flags:
    --deep-check     Parse file contents for richer health metrics
                     (bib entry count, figure catalog count, full_text coverage).
    --no-hash        Skip SHA-256 hashing of artifact contents.
    --detect-import  Probe 8_Manuscript/, manuscript/, paper/ for an existing
                     draft and report import_mode + detected_files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional


SCHEMA_VERSION = "1.0"

# --------------------------------------------------------------------------- #
# Artifact specs                                                              #
# --------------------------------------------------------------------------- #
# (rel_path, severity, consumed_by[], deep_check_kind)

RESEARCH_ARTIFACTS = {
    "sota_review": (
        "step6_sota_review.md", "critical",
        ["blueprint", "draft.intro", "draft.related_work", "draft.discussion", "review.consistency"],
        "size_min:4096",
    ),
    "gap_analysis": (
        "step7_gap_analysis.md", "critical",
        ["blueprint", "draft.intro"],
        "size_min:1024",
    ),
    "hypothesis": (
        "step8_hypothesis_specification.md", "critical",
        ["blueprint", "draft.intro", "draft.methods"],
        "size_min:512",
    ),
    "journal_recommendations": (
        "step8_journal_recommendations.md", "optional",
        ["init.target_journal"],
        "size_min:512",
    ),
    "references_bib": (
        "step4_references.bib", "critical",
        ["draft.intro", "draft.related_work", "draft.discussion", "review.citations", "finalize.bib_prune"],
        "bib_count",
    ),
    "citation_keys": (
        "step4_citation_keys.md", "optional",
        ["review.citations"],
        "size_min:200",
    ),
    "full_text": (
        "step5_full_text/", "optional",
        ["review.deep_citations"],
        "fulltext_coverage",
    ),
    "intro_draft": (
        "step9_manuscript/01_intro.tex", "optional",
        ["draft.intro_validation"],
        "size_min:1024",
    ),
    "related_work_draft": (
        "step9_manuscript/02_relatedwork.tex", "optional",
        ["draft.related_work_validation"],
        "size_min:1024",
    ),
}

ALGORITHM_ARTIFACTS = {
    "architecture_spec": (
        "step1_architecture_spec.md", "critical",
        ["blueprint.pseudocode", "blueprint.notation", "draft.methods"],
        "size_min:2048",
    ),
    "ablation_matrix": (
        "step1_ablation_matrix.md", "critical",
        ["draft.methods", "draft.results"],
        "size_min:512",
    ),
    "analysis_summary": (
        "step4_analysis_summary.md", "critical",
        ["draft.results", "draft.discussion", "review.numbers"],
        "size_min:2048",
    ),
    "figure_catalog": (
        "step5_figure_catalog.md", "critical",
        ["blueprint.figures", "draft.figures"],
        "figure_catalog_count",
    ),
    "experiment_report": (
        "step6_experiment_report.md", "critical",
        ["draft.results", "draft.discussion", "review.consistency"],
        "size_min:5120",
    ),
}

FIGURES_DIR_SPEC = (
    "8_Manuscript/figures/", "critical",
    ["draft.figures", "finalize.latex_package"],
    "figures_dir_count",
)

PRODUCER_COMMANDS = {
    "sota_review": "/research-sota",
    "gap_analysis": "/research-gaps",
    "hypothesis": "/research-hypothesis",
    "journal_recommendations": "/research-hypothesis",
    "references_bib": "/research-export",
    "citation_keys": "/research-export",
    "full_text": "/research-fulltext",
    "intro_draft": "/research-write",
    "related_work_draft": "/research-write",
    "architecture_spec": "/algo-design",
    "ablation_matrix": "/algo-design",
    "analysis_summary": "/algo-analyze",
    "figure_catalog": "/algo-figures",
    "experiment_report": "/algo-report",
    "figures_dir": "/algo-figures",
}

FIG_EXTS = {".pdf", ".png", ".jpg", ".jpeg", ".eps", ".svg"}


# --------------------------------------------------------------------------- #
# Data classes                                                                #
# --------------------------------------------------------------------------- #

@dataclass
class ArtifactEntry:
    expected_path: str
    resolved_path: Optional[str]
    found: bool
    severity: str
    consumed_by: list
    content_hash: Optional[str] = None
    health: dict = field(default_factory=lambda: {"status": "unknown"})


@dataclass
class InventoryReport:
    schema_version: str
    research_session: Optional[str]
    algorithm_session: Optional[str]
    figures_dir: Optional[str]
    from_research: dict = field(default_factory=dict)
    from_algorithm: dict = field(default_factory=dict)
    from_existing_draft: Optional[dict] = None
    import_mode: str = "fresh"
    warnings: list = field(default_factory=list)
    critical_missing: list = field(default_factory=list)
    summary: dict = field(default_factory=dict)


# --------------------------------------------------------------------------- #
# Hashing                                                                     #
# --------------------------------------------------------------------------- #

def hash_path(path: Path) -> str:
    h = hashlib.sha256()
    if path.is_file():
        h.update(path.read_bytes())
    elif path.is_dir():
        # Hash sorted listing of file paths + sizes for stability
        for p in sorted(path.rglob("*")):
            if p.is_file():
                rel = p.relative_to(path).as_posix()
                h.update(f"{rel}|{p.stat().st_size}\n".encode("utf-8"))
    return f"sha256:{h.hexdigest()}"


# --------------------------------------------------------------------------- #
# Deep checks                                                                 #
# --------------------------------------------------------------------------- #

def _bib_entry_keys(bib_path: Path) -> list:
    """Return list of citation keys parsed from a .bib file."""
    text = bib_path.read_text(encoding="utf-8", errors="ignore")
    return re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", text)


def deep_check(path: Path, kind: str, ctx: dict) -> dict:
    """Run the deep-check rule for an artifact and return a health dict.

    `ctx` carries cross-artifact context (e.g., bib_keys for fulltext_coverage).
    """
    if not path.exists():
        return {"status": "unknown"}

    if kind.startswith("size_min:"):
        threshold = int(kind.split(":", 1)[1])
        size = path.stat().st_size if path.is_file() else 0
        if size == 0:
            return {"status": "empty", "size_bytes": 0}
        if size < threshold:
            return {"status": "sparse", "size_bytes": size, "threshold": threshold}
        return {"status": "ok", "size_bytes": size}

    if kind == "bib_count":
        keys = _bib_entry_keys(path)
        ctx["bib_keys"] = keys  # used by fulltext_coverage downstream
        n = len(keys)
        if n == 0:
            return {"status": "empty", "entry_count": 0}
        if n < 10:
            return {"status": "sparse", "entry_count": n}
        return {"status": "ok", "entry_count": n}

    if kind == "fulltext_coverage":
        if not path.is_dir():
            return {"status": "unknown"}
        md_files = [p.stem for p in path.glob("*.md")]
        bib_keys = ctx.get("bib_keys", [])
        if not bib_keys:
            return {"status": "ok", "file_count": len(md_files)}
        matched = sum(1 for k in bib_keys if k in md_files)
        ratio = matched / len(bib_keys)
        coverage = f"{matched}/{len(bib_keys)} keys"
        if ratio < 0.3:
            return {"status": "sparse", "coverage": coverage, "ratio": round(ratio, 3)}
        return {"status": "ok", "coverage": coverage, "ratio": round(ratio, 3)}

    if kind == "figure_catalog_count":
        text = path.read_text(encoding="utf-8", errors="ignore")
        # Count Markdown table rows starting with "| Fig " or "| Table " or "Figure N." style
        rows = re.findall(r"^\|\s*(Fig|Figure|Table)\b", text, flags=re.MULTILINE | re.IGNORECASE)
        # Fallback: count `## Figure N` or `## Table N` headings
        if not rows:
            rows = re.findall(r"^##\s+(Figure|Table)\b", text, flags=re.MULTILINE | re.IGNORECASE)
        n = len(rows)
        ctx["figure_catalog_count"] = n
        if n == 0:
            return {"status": "empty", "figure_count": 0}
        return {"status": "ok", "figure_count": n}

    if kind == "figures_dir_count":
        if not path.is_dir():
            return {"status": "unknown"}
        figs = [p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in FIG_EXTS]
        n = len(figs)
        result = {"status": "ok" if n > 0 else "empty", "file_count": n}
        # Cross-check against figure_catalog if available
        cat_n = ctx.get("figure_catalog_count")
        if cat_n is not None and cat_n > 0 and n < cat_n:
            result["status"] = "sparse"
            result["catalog_expects"] = cat_n
        return result

    return {"status": "unknown"}


# --------------------------------------------------------------------------- #
# Inventory                                                                   #
# --------------------------------------------------------------------------- #

def _resolve_relative(full_path: Path, project_root: Path) -> str:
    try:
        rel = str(full_path.resolve().relative_to(project_root.resolve()))
    except ValueError:
        rel = str(full_path)
    if full_path.is_dir() and not rel.endswith("/"):
        rel += "/"
    return rel


def inventory_group(
    session_path: Optional[Path],
    project_root: Path,
    session_rel: Optional[str],
    spec: dict,
    ctx: dict,
    deep: bool,
    do_hash: bool,
) -> dict:
    results = {}

    if session_path is None or session_rel is None:
        for key, (rel_path, severity, consumed_by, _kind) in spec.items():
            results[key] = asdict(ArtifactEntry(
                expected_path=rel_path,
                resolved_path=None,
                found=False,
                severity=severity,
                consumed_by=consumed_by,
                health={"status": "unknown", "note": "session path not provided"},
            ))
        return results

    # Process bib first so fulltext_coverage has bib_keys in ctx
    ordered_keys = sorted(spec.keys(), key=lambda k: 0 if spec[k][3] == "bib_count" else 1)

    for key in ordered_keys:
        rel_path, severity, consumed_by, kind = spec[key]
        full_path = session_path / rel_path
        found = full_path.exists()
        resolved = _resolve_relative(full_path, project_root) if found else None
        expected = f"{session_rel.rstrip('/')}/{rel_path}"

        entry = ArtifactEntry(
            expected_path=expected,
            resolved_path=resolved,
            found=found,
            severity=severity,
            consumed_by=consumed_by,
        )

        if found:
            entry.health = deep_check(full_path, kind, ctx) if deep else {"status": "ok"}
            if do_hash:
                try:
                    entry.content_hash = hash_path(full_path)
                except Exception as e:  # noqa: BLE001
                    entry.content_hash = None
                    entry.health.setdefault("hash_error", str(e))

        results[key] = asdict(entry)

    return results


def check_figures_dir(project_root: Path, figures_rel: Optional[str], ctx: dict, deep: bool, do_hash: bool) -> dict:
    rel_path, severity, consumed_by, kind = FIGURES_DIR_SPEC
    rel = figures_rel or rel_path
    full_path = project_root / rel
    found = full_path.exists()
    entry = ArtifactEntry(
        expected_path=rel,
        resolved_path=(rel if found else None),
        found=found,
        severity=severity,
        consumed_by=consumed_by,
    )
    if found:
        entry.health = deep_check(full_path, kind, ctx) if deep else {"status": "ok"}
        if do_hash:
            try:
                entry.content_hash = hash_path(full_path)
            except Exception as e:  # noqa: BLE001
                entry.content_hash = None
                entry.health.setdefault("hash_error", str(e))
    return asdict(entry)


# --------------------------------------------------------------------------- #
# Manuscript / import-mode detection                                          #
# --------------------------------------------------------------------------- #

MANUSCRIPT_LATEX_MARKERS = (r"\section{", r"\documentclass", r"\begin{abstract}")
MANUSCRIPT_MD_MARKERS = (r"\cite{", r"\ref{", r"\begin{equation}")


def _detect_kind(path: Path) -> Optional[str]:
    """Return 'latex'|'markdown'|'mixed'|None — None if file is not manuscript-shaped."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    has_latex_struct = any(m in text for m in MANUSCRIPT_LATEX_MARKERS)
    if path.suffix.lower() == ".tex":
        return "latex" if has_latex_struct else None

    if path.suffix.lower() == ".md":
        if not re.search(r"^#\s+\S", text, flags=re.MULTILINE):
            return None
        has_inline_math = bool(re.search(r"\$[^$\n]+\$", text))
        has_tex_macro = any(m in text for m in MANUSCRIPT_MD_MARKERS)
        if has_inline_math or has_tex_macro:
            return "mixed" if has_latex_struct else "markdown"
        return None

    return None


def _guess_sections(filename: str) -> list:
    name = filename.lower()
    candidates = [
        ("introduction", "Introduction"),
        ("intro", "Introduction"),
        ("related", "Related Work"),
        ("background", "Introduction"),
        ("method", "Methods"),
        ("result", "Results"),
        ("experiment", "Results"),
        ("discussion", "Discussion"),
        ("conclusion", "Conclusion"),
        ("abstract", "Abstract"),
    ]
    return sorted({label for needle, label in candidates if needle in name})


def detect_import(project_root: Path) -> Optional[dict]:
    candidates = []
    for sub in ("8_Manuscript", "manuscript", "paper"):
        base = project_root / sub
        if not base.exists():
            continue
        for ext in ("*.tex", "*.md"):
            candidates.extend(base.rglob(ext))

    detected = []
    for path in sorted(set(candidates)):
        kind = _detect_kind(path)
        if kind is None:
            continue
        rel = _resolve_relative(path, project_root)
        detected.append({
            "path": rel,
            "kind": kind,
            "sections_detected": _guess_sections(path.name),
        })

    if not detected:
        return None  # signal "fresh"
    return {"detected_files": detected}


# --------------------------------------------------------------------------- #
# Aggregation                                                                 #
# --------------------------------------------------------------------------- #

def collect_warnings_and_missing(report: InventoryReport) -> None:
    for group in (report.from_research, report.from_algorithm):
        for key, r in group.items():
            health = r.get("health", {}) or {}
            status = health.get("status")
            if not r["found"]:
                if r["severity"] == "critical":
                    report.critical_missing.append({
                        "artifact": key,
                        "path_checked": r["expected_path"],
                        "suggested_command": PRODUCER_COMMANDS.get(key),
                        "consumed_by": r["consumed_by"],
                    })
                else:
                    report.warnings.append({
                        "artifact": key,
                        "issue": "missing_optional",
                        "detail": f"Optional artifact not found at {r['expected_path']}.",
                    })
            elif status in ("empty", "sparse"):
                report.warnings.append({
                    "artifact": key,
                    "issue": status,
                    "detail": json.dumps(health, ensure_ascii=False),
                })


def build_summary(report: InventoryReport) -> dict:
    def tally(group: dict) -> dict:
        total = len(group)
        found = sum(1 for r in group.values() if r["found"])
        critical_missing = sum(
            1 for r in group.values()
            if not r["found"] and r["severity"] == "critical"
        )
        return {"total": total, "found": found, "critical_missing": critical_missing}

    return {
        "schema_version": report.schema_version,
        "from_research": tally(report.from_research),
        "from_algorithm": tally(report.from_algorithm),
        "figures_dir_found": report.from_algorithm.get("figures_dir", {}).get("found", False),
        "import_mode": report.import_mode,
        "import_files_detected": (
            len(report.from_existing_draft.get("detected_files", []))
            if report.from_existing_draft else 0
        ),
        "total_warnings": len(report.warnings),
        "total_critical_missing": len(report.critical_missing),
    }


# --------------------------------------------------------------------------- #
# CLI                                                                         #
# --------------------------------------------------------------------------- #

def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--research-session")
    p.add_argument("--algorithm-session")
    p.add_argument("--figures-dir", default="8_Manuscript/figures/")
    p.add_argument("--project-root", default=".")
    p.add_argument("--output")
    p.add_argument("--deep-check", action="store_true",
                   help="Parse file contents for richer health metrics.")
    p.add_argument("--no-hash", action="store_true",
                   help="Skip SHA-256 content hashing.")
    p.add_argument("--detect-import", action="store_true",
                   help="Probe 8_Manuscript/, manuscript/, paper/ for an existing draft.")
    return p.parse_args()


def main():
    args = parse_args()
    project_root = Path(args.project_root).resolve()
    do_hash = not args.no_hash

    research_path = (project_root / args.research_session).resolve() if args.research_session else None
    algorithm_path = (project_root / args.algorithm_session).resolve() if args.algorithm_session else None

    report = InventoryReport(
        schema_version=SCHEMA_VERSION,
        research_session=args.research_session,
        algorithm_session=args.algorithm_session,
        figures_dir=args.figures_dir,
    )

    ctx: dict = {}

    report.from_research = inventory_group(
        research_path, project_root, args.research_session,
        RESEARCH_ARTIFACTS, ctx, args.deep_check, do_hash,
    )
    report.from_algorithm = inventory_group(
        algorithm_path, project_root, args.algorithm_session,
        ALGORITHM_ARTIFACTS, ctx, args.deep_check, do_hash,
    )
    report.from_algorithm["figures_dir"] = check_figures_dir(
        project_root, args.figures_dir, ctx, args.deep_check, do_hash,
    )

    if args.detect_import:
        existing = detect_import(project_root)
        if existing is not None:
            report.from_existing_draft = existing
            report.import_mode = "import"
        else:
            report.import_mode = "fresh"

    collect_warnings_and_missing(report)
    report.summary = build_summary(report)

    payload = asdict(report)
    out = json.dumps(payload, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
        print(f"Inventory written to {args.output}")
        print(f"Summary: {json.dumps(report.summary, indent=2)}")
    else:
        print(out)


if __name__ == "__main__":
    main()
