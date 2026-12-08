#!/usr/bin/env python3
"""
Research → Knowledge promotion for Lines / Planes / Body (M5 part 2).

Sibling of promote.py (which handles Points). Adapts the 21 remaining
Research cards (12 Lines + 7 Planes + 2 Body) to canonical schema and
writes them to the corresponding 20_Knowledge/ subfolders.

The promotions handle each old type's quirks:
  - Plane:  old `plane_id: A` → drop; old `related_points` → `member_points`
  - Body:   old `related_planes: [F01, F02, ...]` → `modules`;
            B02_Research_Programme_Roadmap → renamed B99_Research_Programme_Roadmap
            (per _META §1.5 prescriptive convention)
  - Line:   old `type: line-debate/evolution/analogy/line` → unified `type: line`
            + new `relation_type: debate/evolution/analogy/causal`
            old `related_points` → `endpoints`
            old `status: open(...)` → `debate_status: open` (debate only)

Usage: python3 promote_other.py [--dry-run | --apply]
"""

from __future__ import annotations
import argparse
import re
import sys
from datetime import date
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("ERROR: PyYAML not installed.\n")
    sys.exit(2)

SCRIPT_DIR = Path(__file__).resolve().parent
KB_ROOT = None
for parent in [SCRIPT_DIR, *SCRIPT_DIR.parents]:
    if (parent / "Knowledge" / "_META.md").exists():
        KB_ROOT = parent
        break
if KB_ROOT is None:
    sys.stderr.write(f"ERROR: cannot locate KB root from {SCRIPT_DIR}\n")
    sys.exit(2)

# Reuse format_field / yaml_quote / serialize_yaml from promote.py
sys.path.insert(0, str(SCRIPT_DIR))
from promote import format_field, yaml_quote, serialize_yaml, parse_frontmatter  # noqa: E402

KNOWLEDGE_DIR = KB_ROOT / "Knowledge"
RESEARCH_KS_DIR = KB_ROOT / "Research" / "20260501_llm-pretraining-sota" / "notes" / "knowledge_system"

# =============================================================================
# Plane promotion
# =============================================================================

PLANE_NAME_BY_LETTER = {
    "A": "Architecture",
    "B": "Scaling Theory",
    "C": "Data Engineering",
    "D": "Training Methodology",
    "E": "Post-Training",
    "F": "Evaluation",
    "G": "Cross-Domain Integration",
}

def promote_plane(research_path: Path, target_dir: Path, dry_run: bool) -> dict:
    text = research_path.read_text(encoding="utf-8")
    old_fm, body = parse_frontmatter(text)
    if old_fm is None:
        return {"status": "error", "id": research_path.stem, "error": "no frontmatter"}

    card_id = research_path.stem  # F01_Architecture
    plane_letter = old_fm.get("plane_id", card_id[1:2]).strip()

    new_fm = {
        "schema_version": "1.0",
        "id": card_id,
        "type": "plane",
        "name": old_fm.get("name", card_id),
        "description": re.sub(r"\s+", " ", old_fm.get("description", "")).strip(),
        "asjc": [1702, 1706] if plane_letter != "G" else [1702, 2805, 1711],
        "asjc_label": ["AI", "CS-Apps"] if plane_letter != "G" else ["AI", "Cog-Neuro", "Signal-Proc"],
        "cpc": ["G06N3/02"] if plane_letter != "G" else ["A61B5/372", "G06N3/02"],
        "cpc_label": ["neural-networks"] if plane_letter != "G" else ["EEG-analysis", "neural-networks"],
        "tags": ["LLM", "foundation-model", PLANE_NAME_BY_LETTER.get(plane_letter, "").lower().replace(" ", "-")],
        "domain": ["AI"] if plane_letter != "G" else ["AI", "Neuroscience"],
        "field": ["NLP", "LLM"] if plane_letter != "G" else ["BCI", "EEG", "LLM"],
        "status": "stable",
        "created": str(date.today()),
        "updated": str(date.today()),
        "parent": None,
        "parts": [],
        "depends_on": [],
        "caused_by": [],
        "causes": [],
        "related_lines": old_fm.get("related_lines") or [],
        "related_planes": [],
        "related_body": ["B01_LLM_Training_System"],
        "member_points": old_fm.get("related_points") or [],
        "adjacent_planes": [],
    }

    target = target_dir / research_path.name
    new_text = serialize_yaml(new_fm) + "\n" + body
    if not dry_run:
        target.write_text(new_text, encoding="utf-8")
    return {
        "status": "would_write" if dry_run else "wrote",
        "id": card_id,
        "target": str(target.relative_to(KB_ROOT)),
        "member_points_count": len(new_fm["member_points"]),
        "related_lines_count": len(new_fm["related_lines"]),
    }

# =============================================================================
# Body promotion
# =============================================================================

def promote_body(research_path: Path, target_dir: Path, dry_run: bool) -> dict:
    text = research_path.read_text(encoding="utf-8")
    old_fm, body = parse_frontmatter(text)
    if old_fm is None:
        return {"status": "error", "id": research_path.stem, "error": "no frontmatter"}

    # Rename B02_Research_Programme_Roadmap → B99_Research_Programme_Roadmap (prescriptive)
    # Strip "_Body" suffix
    old_stem = research_path.stem
    if "Research_Programme_Roadmap" in old_stem:
        new_id = "B99_Research_Programme_Roadmap"
        body_role = "prescriptive"
    elif "LLM_Training_System" in old_stem:
        new_id = "B01_LLM_Training_System"
        body_role = "descriptive"
    else:
        new_id = old_stem.replace("_Body", "")
        body_role = "descriptive"

    # Resolve plane references: old has [F01, F02, ...] (short form)
    # New canonical wants full IDs like F01_Architecture
    raw_modules = old_fm.get("related_planes") or []
    # Coerce string → single-element list (some Research cards have related_planes: F07)
    if isinstance(raw_modules, str):
        raw_modules = [raw_modules]
    PLANE_FULL = {
        "F01": "F01_Architecture",
        "F02": "F02_Scaling_Theory",
        "F03": "F03_Data_Engineering",
        "F04": "F04_Training_Methodology",
        "F05": "F05_Post-Training",
        "F06": "F06_Evaluation",
        "F07": "F07_Cross-Domain_Integration",
    }
    modules = [PLANE_FULL.get(m, m) for m in raw_modules]

    new_fm = {
        "schema_version": "1.0",
        "id": new_id,
        "type": "body",
        "name": old_fm.get("name", new_id),
        "description": re.sub(r"\s+", " ", old_fm.get("description", "")).strip(),
        "asjc": [1702, 1706],
        "asjc_label": ["AI", "CS-Apps"],
        "tags": ["LLM", "foundation-model", "training", "alignment", "system"],
        "domain": ["AI"],
        "field": ["NLP", "LLM"],
        "status": "stable",
        "created": str(date.today()),
        "updated": str(date.today()),
        "parent": None,
        "parts": [],
        "depends_on": [],
        "caused_by": [],
        "causes": [],
        "related_lines": [],
        "related_planes": modules,
        "related_body": [],
        "body_role": body_role,
        "modules": modules,
        "feedback_loops": [],
    }

    target = target_dir / f"{new_id}.md"
    new_text = serialize_yaml(new_fm) + "\n" + body
    if not dry_run:
        target.write_text(new_text, encoding="utf-8")
    return {
        "status": "would_write" if dry_run else "wrote",
        "old_id": old_stem,
        "id": new_id,
        "body_role": body_role,
        "target": str(target.relative_to(KB_ROOT)),
        "modules": modules,
    }

# =============================================================================
# Line promotion
# =============================================================================

LINE_RELATION_BY_TYPE = {
    "line-debate": "debate",
    "line-evolution": "evolution",
    "line-analogy": "analogy",
    "line": "causal",  # generic line falls back to causal (used by L01_Causal_Chains)
}

LINE_RELATION_BY_PREFIX = {
    "D": "debate",
    "E": "evolution",
    "A": "analogy",
    "L": "causal",
    "H": "hierarchy",
}

def promote_line(research_path: Path, target_dir: Path, dry_run: bool) -> dict:
    text = research_path.read_text(encoding="utf-8")
    old_fm, body = parse_frontmatter(text)
    if old_fm is None:
        return {"status": "error", "id": research_path.stem, "error": "no frontmatter"}

    card_id = research_path.stem  # D01_Dense_vs_MoE
    prefix = card_id[0]
    relation_type = LINE_RELATION_BY_TYPE.get(old_fm.get("type", "")) or \
                    LINE_RELATION_BY_PREFIX.get(prefix, "causal")

    # Endpoints: from old `related_points`
    raw_endpoints = old_fm.get("related_points")
    if isinstance(raw_endpoints, str):
        # Special case e.g. "ALL P01-P30" — keep as comment / empty list
        endpoints = []
    else:
        endpoints = raw_endpoints or []

    # Debate status from old `status`
    debate_status = None
    if relation_type == "debate":
        s = old_fm.get("status", "")
        if "未收斂" in s or "open" in s.lower():
            debate_status = "open"
        elif "部分" in s or "partial" in s.lower():
            debate_status = "partial"
        elif "實質" in s or "converged" in s.lower():
            debate_status = "converged"
        else:
            debate_status = "open"

    # Tags
    tags = ["LLM", "foundation-model"]
    if relation_type == "analogy":
        tags.append("cross-domain")
    if "EEG" in old_fm.get("name", "") or "EEG" in old_fm.get("description", ""):
        tags.append("EEG")

    new_fm = {
        "schema_version": "1.0",
        "id": card_id,
        "type": "line",
        "name": old_fm.get("name", card_id),
        "description": re.sub(r"\s+", " ", old_fm.get("description", "")).strip(),
        "asjc": [1702, 1706],
        "asjc_label": ["AI", "CS-Apps"],
        "tags": tags,
        "domain": ["AI"],
        "field": ["NLP", "LLM"],
        "status": "stable",
        "created": str(date.today()),
        "updated": str(date.today()),
        "parent": None,
        "parts": [],
        "depends_on": [],
        "caused_by": [],
        "causes": [],
        "related_lines": [],
        "related_planes": [],
        "related_body": ["B01_LLM_Training_System"],
        "relation_type": relation_type,
        "endpoints": endpoints,
    }
    if debate_status:
        new_fm["debate_status"] = debate_status

    target = target_dir / research_path.name
    new_text = serialize_yaml(new_fm) + "\n" + body
    if not dry_run:
        target.write_text(new_text, encoding="utf-8")
    return {
        "status": "would_write" if dry_run else "wrote",
        "id": card_id,
        "relation_type": relation_type,
        "debate_status": debate_status,
        "endpoints_count": len(endpoints),
        "target": str(target.relative_to(KB_ROOT)),
    }

# =============================================================================
# Main
# =============================================================================

def find_candidates() -> dict[str, list[Path]]:
    """Find 10_Research/ Lines / Planes / Body not yet in 20_Knowledge/."""
    out = {"plane": [], "body": [], "line": []}

    knowledge_planes = {p.stem for p in (KNOWLEDGE_DIR / "30-Planes").glob("*.md")}
    for p in (RESEARCH_KS_DIR / "30-Planes").glob("F*.md"):
        if p.stem not in knowledge_planes:
            out["plane"].append(p)

    knowledge_bodies = {p.stem for p in (KNOWLEDGE_DIR / "40-Body").glob("*.md")}
    for p in (RESEARCH_KS_DIR / "40-Body").glob("B*.md"):
        # Account for the "_Body" suffix difference
        candidate_name = p.stem.replace("_Body", "")
        if candidate_name == "B02_Research_Programme_Roadmap":
            candidate_name = "B99_Research_Programme_Roadmap"
        if candidate_name not in knowledge_bodies:
            out["body"].append(p)

    knowledge_lines = {p.stem for p in (KNOWLEDGE_DIR / "20-Lines").glob("*.md")}
    for p in (RESEARCH_KS_DIR / "20-Lines").glob("[A-Z]*.md"):
        if p.name.startswith("_"):
            continue
        if p.stem not in knowledge_lines:
            out["line"].append(p)

    for k in out:
        out[k] = sorted(out[k])
    return out

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if not args.dry_run and not args.apply:
        sys.stderr.write("Specify --dry-run or --apply\n")
        return 2
    dry = args.dry_run

    cands = find_candidates()
    total = sum(len(v) for v in cands.values())
    print(f"{'(dry-run) ' if dry else ''}Promoting {total} cards: "
          f"{len(cands['plane'])} planes + {len(cands['body'])} body + {len(cands['line'])} lines")
    print()

    fail = 0

    # Planes
    if cands["plane"]:
        print("─── Planes ───")
        target_dir = KNOWLEDGE_DIR / "30-Planes"
        for p in cands["plane"]:
            info = promote_plane(p, target_dir, dry)
            if info["status"] == "error":
                fail += 1
                print(f"  ✗ {info['id']}: {info['error']}")
            else:
                print(f"  ✓ {info['id']:35s} → {info['target']}  "
                      f"({info['member_points_count']} pts, {info['related_lines_count']} lines)")
        print()

    # Body
    if cands["body"]:
        print("─── Body ───")
        target_dir = KNOWLEDGE_DIR / "40-Body"
        for p in cands["body"]:
            info = promote_body(p, target_dir, dry)
            if info["status"] == "error":
                fail += 1
                print(f"  ✗ {info['old_id']}: {info['error']}")
            else:
                rename = " (renamed)" if info["old_id"] != info["id"] else ""
                print(f"  ✓ {info['old_id']:42s} → {info['target']}{rename}  [{info['body_role']}]")
        print()

    # Lines
    if cands["line"]:
        print("─── Lines ───")
        target_dir = KNOWLEDGE_DIR / "20-Lines"
        for p in cands["line"]:
            info = promote_line(p, target_dir, dry)
            if info["status"] == "error":
                fail += 1
                print(f"  ✗ {info['id']}: {info['error']}")
            else:
                ds = f" [{info['debate_status']}]" if info["debate_status"] else ""
                print(f"  ✓ {info['id']:35s} → {info['target']}  "
                      f"[{info['relation_type']}{ds}]  ({info['endpoints_count']} endpoints)")
        print()

    print(f"Summary: {total-fail} {'would-write' if dry else 'wrote'}, {fail} errors")
    return 0 if fail == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
