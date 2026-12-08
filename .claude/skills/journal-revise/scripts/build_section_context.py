#!/usr/bin/env python3
"""Build a Tier-1 whole-picture context manifest for one section, used at the
start of journal-revise Phase 3 (Pass B — subsection enrichment).

The Pass B refinement loop must enter each section with the complete set of
upstream materials that section is allowed to draw from — blueprint excerpts,
preprocess files, Research-Agent artifacts, Algorithm-Agent artifacts, and the
specific bib entries the blueprint allocated to this section. This script
parses `step1_blueprint.md` §5/§6/§7 for the requested section, resolves all
named artifacts against `step0_session_config.json` (which knows where the
upstream Research and Algorithm sessions live), and emits a JSON manifest
listing every file the LLM should Read before touching any subsection.

The manifest is "blueprint-driven" — it lists only what the blueprint allocates
to this section, plus the small set of preprocess files that every section of
that type structurally depends on (acronyms_glossary.md for all sections,
notation_glossary.md + equation_plan.md for Methods, etc.). This keeps the
context window bounded and prevents Pass B from pulling in evidence the
blueprint did not allocate — which would be the same anti-pattern Step 2 was
designed to avoid (see journal-blueprint Phase 1b §6 "Evidence Mapping").

Usage
-----
    python build_section_context.py \\
        --session-path Journal/2026-04_eeg-adhd \\
        --section methods \\
        --output Journal/2026-04_eeg-adhd/step4_draft_v2/_section_context_methods.json

Exit codes
----------
    0  manifest written
    1  blueprint or session config missing / unparseable
    2  section name not present in blueprint §6 evidence mapping
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


SECTION_INDEX = {
    "abstract": "0",
    "introduction": "1",
    "related_work": "2",
    "methods": "3",
    "results": "4",
    "discussion": "5",
    "conclusion": "6",
}

SECTION_FILE_NAME = {
    "abstract": "00_abstract.tex",
    "introduction": "01_introduction.tex",
    "related_work": "02_related_work.tex",
    "methods": "03_methods.tex",
    "results": "04_results.tex",
    "discussion": "05_discussion.tex",
    "conclusion": "06_conclusion.tex",
}

# Files that every section of a given type structurally depends on, even if the
# blueprint's evidence mapping does not name them explicitly. Keeping this list
# narrow is intentional — it's the anti-fabrication floor (acronym/notation/
# claim-id ground truth), not a kitchen sink.
PER_SECTION_CORE_PREPROCESS: dict[str, list[str]] = {
    "introduction": ["acronyms_glossary.md"],
    "related_work": ["acronyms_glossary.md", "baselines_registry.md"],
    "methods": [
        "acronyms_glossary.md",
        "notation_glossary.md",
        "equation_plan.md",
        "pseudocode.md",
    ],
    "results": [
        "acronyms_glossary.md",
        "figure_captions.md",
        "table_captions.md",
        "claims_map.md",
    ],
    "discussion": [
        "acronyms_glossary.md",
        "figure_captions.md",
        "table_captions.md",
        "claims_map.md",
    ],
    "conclusion": ["acronyms_glossary.md"],
    "abstract": ["acronyms_glossary.md", "claims_map.md"],
}

# Map blueprint shorthand artifact names to (upstream_session_key, prefix) so
# `analysis_summary.md` resolves to <algorithm_session>/step4_analysis_summary.md
# regardless of how the blueprint phrases it.
UPSTREAM_ARTIFACT_MAP: dict[str, tuple[str, str]] = {
    "sota_review.md": ("research_session", "step6_sota_review.md"),
    "step6_sota_review.md": ("research_session", "step6_sota_review.md"),
    "gap_analysis.md": ("research_session", "step7_gap_analysis.md"),
    "step7_gap_analysis.md": ("research_session", "step7_gap_analysis.md"),
    "hypothesis_specification.md": (
        "research_session",
        "step8_hypothesis_specification.md",
    ),
    "step8_hypothesis_specification.md": (
        "research_session",
        "step8_hypothesis_specification.md",
    ),
    "journal_recommendations.md": (
        "research_session",
        "step8_journal_recommendations.md",
    ),
    "references.bib": ("research_session", "step4_references.bib"),
    "step4_references.bib": ("research_session", "step4_references.bib"),
    "citation_keys.md": ("research_session", "step4_citation_keys.md"),
    "01_intro.tex": ("research_session", "step9_manuscript/01_intro.tex"),
    "02_relatedwork.tex": (
        "research_session",
        "step9_manuscript/02_relatedwork.tex",
    ),
    "architecture_spec.md": ("algorithm_session", "step1_architecture_spec.md"),
    "step1_architecture_spec.md": (
        "algorithm_session",
        "step1_architecture_spec.md",
    ),
    "ablation_matrix.md": ("algorithm_session", "step1_ablation_matrix.md"),
    "step1_ablation_matrix.md": ("algorithm_session", "step1_ablation_matrix.md"),
    "analysis_summary.md": ("algorithm_session", "step4_analysis_summary.md"),
    "step4_analysis_summary.md": (
        "algorithm_session",
        "step4_analysis_summary.md",
    ),
    "figure_catalog.md": ("algorithm_session", "step5_figure_catalog.md"),
    "step5_figure_catalog.md": ("algorithm_session", "step5_figure_catalog.md"),
    "experiment_report.md": ("algorithm_session", "step6_experiment_report.md"),
    "step6_experiment_report.md": (
        "algorithm_session",
        "step6_experiment_report.md",
    ),
}


def load_session_config(session_path: Path) -> dict:
    config_path = session_path / "step0_session_config.json"
    if not config_path.exists():
        print(
            f"ERROR: step0_session_config.json not found in {session_path}",
            file=sys.stderr,
        )
        sys.exit(1)
    try:
        return json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"ERROR: cannot parse step0_session_config.json: {e}", file=sys.stderr)
        sys.exit(1)


def slice_section_block(blueprint_text: str, top_heading: str, section_idx: str) -> str:
    """Extract the markdown block under '## {top_heading}' for `section_idx`.

    `top_heading` is the §6 / §7 etc. heading text we expect, e.g. "6. Evidence
    Mapping". We then locate the §6.{section_idx} subheading and slice until
    the next §6.{X} subheading or the next top-level §7 heading.
    """
    top_re = re.compile(
        rf"^##\s+{re.escape(top_heading)}\s*$", re.MULTILINE
    )
    top_match = top_re.search(blueprint_text)
    if not top_match:
        return ""
    after_top = blueprint_text[top_match.end():]
    end_top = re.search(r"^##\s+\d+\.\s", after_top, re.MULTILINE)
    top_block = after_top if end_top is None else after_top[: end_top.start()]

    sub_re = re.compile(
        rf"^###\s+(?:6\.|7\.)?{re.escape(section_idx)}\b.*$", re.MULTILINE
    )
    sub_match = sub_re.search(top_block)
    if not sub_match:
        return ""
    after_sub = top_block[sub_match.end():]
    end_sub = re.search(r"^###\s+", after_sub, re.MULTILINE)
    return after_sub if end_sub is None else after_sub[: end_sub.start()]


def extract_artifact_names(block: str) -> list[str]:
    """Pull file names like `analysis_summary.md`, `references.bib`, etc. from a
    blueprint block. Conservative: only matches strings ending in known
    extensions (.md / .bib / .tex / .yaml / .yml / .json)."""
    pattern = re.compile(
        r"`?([A-Za-z0-9_./-]+\.(?:md|bib|tex|yaml|yml|json))`?"
    )
    seen: list[str] = []
    for raw in pattern.findall(block):
        # strip leading directory hints; we only want the basename for lookup
        name = raw.split("/")[-1]
        if name not in seen:
            seen.append(name)
    return seen


def extract_citation_keys(block: str) -> list[str]:
    """Pull bib citation keys from the 'Citation keys expected' line of an
    evidence-mapping block. Recognized formats:

        Citation keys expected: [Smith2024, Wang2023, ...]
        Citation keys expected: Smith2024, Wang2023, Liu2022
    """
    line_re = re.compile(
        r"Citation keys expected[^\n]*", re.IGNORECASE
    )
    keys: list[str] = []
    for line in line_re.findall(block):
        # strip the 'Citation keys expected' prefix so the regex does not match
        # the words 'Citation' / 'keys' / 'expected' as if they were keys.
        line = re.sub(r"^.*?:", "", line, count=1)
        for tok in re.findall(r"[A-Za-z][A-Za-z0-9_+]{2,}\d{2,4}[A-Za-z]?", line):
            if tok not in keys:
                keys.append(tok)
    return keys


def extract_subsection_outline(blueprint_text: str, section_idx: str) -> list[dict]:
    """Pull §7.{section_idx} subsection list with per-subsection thesis +
    evidence + transition blocks. Returns one dict per subsection."""
    block = slice_section_block(blueprint_text, "7. Subsection Outline", section_idx)
    if not block:
        return []
    sub_re = re.compile(
        r"^####\s+§?(\d+\.\d+)\s*(.*)$", re.MULTILINE
    )
    matches = list(sub_re.finditer(block))
    out: list[dict] = []
    for i, m in enumerate(matches):
        sub_id = m.group(1)
        title = m.group(2).strip()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(block)
        body = block[m.end(): end].strip()
        out.append(
            {
                "subsection_id": sub_id,
                "title": title,
                "body": body,
                "evidence_mentioned_in_outline": extract_artifact_names(body),
                "citation_keys_in_outline": extract_citation_keys(body),
            }
        )
    return out


def resolve_path(
    artifact: str,
    session_path: Path,
    upstream: dict[str, Path | None],
) -> tuple[Path | None, str]:
    """Resolve a blueprint shorthand artifact name to an absolute path. Returns
    (path or None, kind) where kind ∈ {preprocess, research, algorithm, draft,
    blueprint, unresolved}."""
    name = artifact.split("/")[-1]

    # 1. preprocess/* — search step1_preprocess directly
    preprocess_dir = session_path / "step1_preprocess"
    candidate = preprocess_dir / name
    if candidate.exists():
        return candidate, "preprocess"

    # 2. session-level files
    for fname, kind in (
        ("step1_blueprint.md", "blueprint"),
        ("step2_global_config.json", "global_config"),
    ):
        if name == fname:
            p = session_path / fname
            return (p if p.exists() else None, kind if p.exists() else "unresolved")

    # 3. upstream Research / Algorithm artifacts
    if name in UPSTREAM_ARTIFACT_MAP:
        upstream_key, rel = UPSTREAM_ARTIFACT_MAP[name]
        root = upstream.get(upstream_key)
        if root is None:
            return None, "unresolved"
        p = root / rel
        return (p if p.exists() else None, upstream_key.replace("_session", ""))

    return None, "unresolved"


def find_filtered_bib(
    research_root: Path | None, keys: list[str]
) -> dict[str, list[str]]:
    """Return {key: [block lines]} for each requested cite key, by parsing
    references.bib with a small @entry{key, ... } recognizer. Used so the LLM
    can load only the relevant bib entries instead of the whole file."""
    if research_root is None or not keys:
        return {}
    bib_path = research_root / "step4_references.bib"
    if not bib_path.exists():
        return {}
    text = bib_path.read_text(encoding="utf-8", errors="ignore")
    out: dict[str, list[str]] = {}
    pattern = re.compile(
        r"@\w+\{\s*([^,\s]+)\s*,", re.MULTILINE
    )
    matches = list(pattern.finditer(text))
    for i, m in enumerate(matches):
        key = m.group(1).strip()
        if key not in keys:
            continue
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        # find the closing brace at the entry's depth
        block = text[m.start():end]
        depth = 0
        cut = len(block)
        for j, ch in enumerate(block):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    cut = j + 1
                    break
        out[key] = block[:cut].splitlines()
    return out


def build(
    session_path: Path, section: str, draft_dir: Path | None
) -> dict[str, Any]:
    if section not in SECTION_INDEX:
        print(
            f"ERROR: unknown section '{section}'. Valid: {sorted(SECTION_INDEX)}",
            file=sys.stderr,
        )
        sys.exit(2)
    section_idx = SECTION_INDEX[section]

    config = load_session_config(session_path)
    upstream = {
        "research_session": (
            Path(config["research_session"]) if config.get("research_session") else None
        ),
        "algorithm_session": (
            Path(config["algorithm_session"]) if config.get("algorithm_session") else None
        ),
    }

    blueprint_path = session_path / "step1_blueprint.md"
    if not blueprint_path.exists():
        print(f"ERROR: step1_blueprint.md not found at {blueprint_path}", file=sys.stderr)
        sys.exit(1)
    blueprint_text = blueprint_path.read_text(encoding="utf-8")

    profile_block = slice_section_block(
        blueprint_text, "5. Section Profiles", section_idx
    )
    evidence_block = slice_section_block(
        blueprint_text, "6. Evidence Mapping", section_idx
    )
    if not evidence_block:
        print(
            f"ERROR: blueprint §6.{section_idx} ({section}) not found — "
            f"section is not allocated in evidence mapping",
            file=sys.stderr,
        )
        sys.exit(2)

    subsection_outline = extract_subsection_outline(blueprint_text, section_idx)

    # Files mentioned anywhere in §6.X for this section
    blueprint_artifacts = extract_artifact_names(evidence_block)
    citation_keys = extract_citation_keys(evidence_block)
    # also scan subsection outline bodies for additional artifact mentions
    for sub in subsection_outline:
        for art in sub["evidence_mentioned_in_outline"]:
            if art not in blueprint_artifacts:
                blueprint_artifacts.append(art)
        for k in sub["citation_keys_in_outline"]:
            if k not in citation_keys:
                citation_keys.append(k)

    # Add the per-section structural floor
    core_files = PER_SECTION_CORE_PREPROCESS.get(section, [])
    all_artifacts = list(core_files)
    for art in blueprint_artifacts:
        if art not in all_artifacts:
            all_artifacts.append(art)

    resolved: list[dict[str, Any]] = []
    unresolved: list[str] = []
    for art in all_artifacts:
        path, kind = resolve_path(art, session_path, upstream)
        if path is None:
            unresolved.append(art)
            continue
        resolved.append(
            {
                "artifact": art,
                "kind": kind,
                "path": str(path),
                "from_blueprint_evidence_mapping": art in blueprint_artifacts,
                "from_per_section_core": art in core_files,
            }
        )

    # Filtered bib entries: only the keys allocated to this section
    bib_subset = find_filtered_bib(upstream["research_session"], citation_keys)

    # Adjacent context — sliding window state lives in the draft dir
    sliding_state: dict[str, Any] = {}
    if draft_dir is not None:
        state_path = draft_dir / "_sliding_window_state.json"
        if state_path.exists():
            try:
                sliding_state = json.loads(
                    state_path.read_text(encoding="utf-8")
                )
            except json.JSONDecodeError:
                sliding_state = {"_parse_error": str(state_path)}

    section_file = SECTION_FILE_NAME.get(section)
    current_draft_path = (
        str(draft_dir / section_file)
        if (draft_dir is not None and section_file)
        else None
    )

    return {
        "session_path": str(session_path),
        "section": section,
        "section_index": section_idx,
        "section_file": section_file,
        "current_draft_path": current_draft_path,
        "blueprint_excerpts": {
            "section_profile_§5": profile_block.strip(),
            "evidence_mapping_§6": evidence_block.strip(),
        },
        "subsection_outline": subsection_outline,
        "tier1_files_to_load": resolved,
        "unresolved_artifacts": unresolved,
        "citation_keys_allocated": citation_keys,
        "filtered_bib_entries": bib_subset,
        "adjacent_context": {
            "sliding_window_state_path": (
                str(draft_dir / "_sliding_window_state.json")
                if draft_dir is not None
                else None
            ),
            "section_summaries": {
                k: v.get("summary")
                for k, v in (sliding_state.get("sections") or {}).items()
                if isinstance(v, dict)
            },
        },
        "load_order_hint": [
            "blueprint_excerpts.section_profile_§5",
            "blueprint_excerpts.evidence_mapping_§6",
            "subsection_outline",
            "tier1_files_to_load[*]",
            "filtered_bib_entries",
            "adjacent_context.section_summaries",
            "current_draft_path",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--session-path", required=True, type=Path, help="Journal session root"
    )
    parser.add_argument(
        "--section",
        required=True,
        choices=sorted(SECTION_INDEX.keys()),
        help="Section to build context for",
    )
    parser.add_argument(
        "--draft-dir",
        type=Path,
        default=None,
        help="Draft directory the revise pass is writing to (e.g. step4_draft_v2). "
        "If provided, the manifest includes the current section file path and "
        "adjacent sliding-window summaries.",
    )
    parser.add_argument(
        "--output", required=True, type=Path, help="JSON manifest output path"
    )
    args = parser.parse_args()

    if not args.session_path.exists():
        print(f"ERROR: session path not found: {args.session_path}", file=sys.stderr)
        return 1

    manifest = build(args.session_path, args.section, args.draft_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    n_files = len(manifest["tier1_files_to_load"])
    n_unresolved = len(manifest["unresolved_artifacts"])
    n_keys = len(manifest["citation_keys_allocated"])
    n_subs = len(manifest["subsection_outline"])
    print(
        f"Wrote section context: {args.output}\n"
        f"  section: {args.section} (§{manifest['section_index']})\n"
        f"  files to load: {n_files}\n"
        f"  unresolved artifacts: {n_unresolved}\n"
        f"  bib keys allocated: {n_keys}\n"
        f"  subsections: {n_subs}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
