#!/usr/bin/env python3
"""
LVM / LSM / LEM modality promotion (M5 part 3 — light integration).

Each modality's Research folder uses different conventions than LLM:
  - 10-Literature/ instead of 10-Points/
  - Natural names (CLIP.md, HuBERT.md, LaBraM.md) instead of P01_xxx
  - Sparser frontmatter (often just title)
  - Lines/Planes use Plane-N-Name or Plane_A-Name patterns

Strategy: copy as-is into modality subfolders, add minimal canonical frontmatter.

Layout produced:
  20_Knowledge/10-Points/{LVM,LSM,LEM}/<original_filename>.md
  20_Knowledge/20-Lines/{LVM,LSM,LEM}/<original_filename>.md
  20_Knowledge/30-Planes/{LVM,LSM,LEM}/<original_filename>.md
  20_Knowledge/40-Body/B02_LVM_<original>.md  (and B03/B04 for LSM/LEM)

ID convention (per validate.py, id must match filename stem):
  - Use original stem (e.g., CLIP, DINOv2, HuBERT) — not P01_xxx
  - Body cards get renamed with B02/B03/B04 prefix

Usage: python3 promote_modality.py [--dry-run | --apply]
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

# Reuse serializer from promote.py
sys.path.insert(0, str(SCRIPT_DIR))
from promote import format_field, yaml_quote, serialize_yaml, parse_frontmatter  # noqa: E402

KNOWLEDGE_DIR = KB_ROOT / "Knowledge"

# ============================================================================
# Modality config
# ============================================================================

MODALITIES = {
    "LVM": {
        "research": "10_Research/20260501_lvm-pretraining-sota/notes/knowledge_system",
        "asjc": [1702, 1706, 1707],
        "asjc_label": ["AI", "CS-Apps", "Computer-Vision"],
        "domain": ["AI"],
        "field": ["LVM", "Computer-Vision"],
        "tags_default": ["LVM", "vision", "foundation-model"],
        "body_prefix": "B02",
    },
    "LSM": {
        "research": "10_Research/20260501_lsm-pretraining-sota/notes/knowledge_system",
        "asjc": [1702, 1706, 1711],
        "asjc_label": ["AI", "CS-Apps", "Signal-Processing"],
        "domain": ["AI"],
        "field": ["LSM", "Speech", "Audio"],
        "tags_default": ["LSM", "speech", "audio", "foundation-model"],
        "body_prefix": "B03",
    },
    "LEM": {
        "research": "10_Research/20260502_lem-pretraining-sota/notes/knowledge_system",
        "asjc": [1702, 1706, 1711, 2805],
        "asjc_label": ["AI", "CS-Apps", "Signal-Processing", "Cognitive-Neuroscience"],
        "domain": ["AI", "Neuroscience"],
        "field": ["LEM", "EEG", "BCI"],
        "tags_default": ["LEM", "EEG", "BCI", "foundation-model"],
        "body_prefix": "B04",
    },
}

LAYER_TO_KB = {
    "10-Literature": "10-Points",   # rename
    "20-Lines": "20-Lines",
    "30-Planes": "30-Planes",
    "40-Body": "40-Body",
}

LAYER_TO_TYPE = {
    "10-Points": "point",
    "20-Lines": "line",
    "30-Planes": "plane",
    "40-Body": "body",
}

# ============================================================================
# Helpers
# ============================================================================

def extract_h1_title(text: str) -> str:
    """First # heading in body."""
    m = re.search(r"^#\s+(.+?)$", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


def extract_first_blockquote(text: str) -> str:
    """First > blockquote line(s) — often the 1-line description."""
    m = re.search(r"^>\s*\*\*[^*]+\*\*[::]?\s*(.+?)$", text, re.MULTILINE)
    if m:
        return m.group(1).strip()
    m = re.search(r"^>\s+(.+?)$", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


# ============================================================================
# Build canonical frontmatter
# ============================================================================

def build_frontmatter(
    research_path: Path,
    layer_kb: str,
    modality: str,
    target_id: str,
) -> tuple[dict, str]:
    """Return (new_frontmatter, body_text)."""
    text = research_path.read_text(encoding="utf-8")
    old_fm, body = parse_frontmatter(text)
    if old_fm is None:
        old_fm = {}
        body = text  # whole text becomes body if no frontmatter

    typ = LAYER_TO_TYPE[layer_kb]
    cfg = MODALITIES[modality]

    # Use existing name/description if available, else extract from H1
    name = old_fm.get("name") or extract_h1_title(body) or research_path.stem
    name = re.sub(r"\s+", " ", name).strip()
    description = old_fm.get("description") or extract_first_blockquote(body) or ""
    description = re.sub(r"\s+", " ", description).strip()
    if len(description) > 280:
        description = description[:277] + "..."

    fm = {
        "schema_version": "1.0",
        "id": target_id,
        "type": typ,
        "name": name,
        "description": description,
        "asjc": cfg["asjc"],
        "asjc_label": cfg["asjc_label"],
        "cpc": [],
        "cpc_label": [],
        "tags": list(cfg["tags_default"]),
        "domain": cfg["domain"],
        "field": cfg["field"],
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
        "related_body": [],
    }

    # Type-specific extras
    if typ == "point":
        fm["source"] = ""
        fm["year"] = 0
        fm["claim_type"] = "methodological"
    elif typ == "line":
        # Try to infer relation_type from filename
        stem = research_path.stem.lower()
        if "debate" in stem or "contrast" in stem:
            rt = "debate"
        elif "evolution" in stem or "evolutionary" in stem or "process-flow" in stem:
            rt = "evolution"
        elif "analogy" in stem:
            rt = "analogy"
        elif "causal" in stem:
            rt = "causal"
        elif "hierarch" in stem:
            rt = "hierarchy"
        elif "depend" in stem:
            rt = "dependency"
        elif "loop" in stem:
            rt = "causal"  # feedback loop = causal cycle
        else:
            rt = "causal"
        fm["relation_type"] = rt
        fm["endpoints"] = []
    elif typ == "plane":
        fm["member_points"] = []
        fm["adjacent_planes"] = []
    elif typ == "body":
        # Heuristic: prescriptive only if "roadmap" or "programme" in name
        is_prescriptive = any(kw in name.lower() for kw in
                              ["roadmap", "programme", "program", "計畫", "plan"])
        fm["body_role"] = "prescriptive" if is_prescriptive else "descriptive"
        fm["modules"] = []
        fm["feedback_loops"] = []

    return fm, body


# ============================================================================
# Promotion logic
# ============================================================================

def find_files(modality: str) -> dict[str, list[Path]]:
    """Return {kb_layer: [paths]} for one modality."""
    cfg = MODALITIES[modality]
    research_dir = KB_ROOT / cfg["research"]
    out = {}
    for old_layer, new_layer in LAYER_TO_KB.items():
        d = research_dir / old_layer
        if not d.exists():
            continue
        files = sorted(p for p in d.glob("*.md") if not p.name.startswith("_"))
        out[new_layer] = files
    return out


def promote_one(
    research_path: Path,
    layer_kb: str,
    modality: str,
    dry_run: bool,
) -> dict:
    """Promote one card. Returns info dict."""
    cfg = MODALITIES[modality]

    if layer_kb == "40-Body":
        # Body files go to 40-Body/ root with modality prefix
        # Rename: original_stem → B02_LVM_<sanitized> (LVM example)
        stem = research_path.stem
        # sanitize: replace dashes/spaces with underscore, drop modality dupes
        sanitized = re.sub(r"[\s\-]+", "_", stem)
        sanitized = re.sub(r"_+", "_", sanitized)
        # Dedupe leading modality token in original name (e.g. "LVM_System_MOC" → "System_MOC")
        if sanitized.upper().startswith(modality + "_"):
            sanitized = sanitized[len(modality)+1:]
        target_id = f"{cfg['body_prefix']}_{modality}_{sanitized}"
        target_path = KNOWLEDGE_DIR / "40-Body" / f"{target_id}.md"
    else:
        # Other layers go to <layer>/<MODALITY>/ subfolder, keep original filename
        target_id = research_path.stem
        target_path = KNOWLEDGE_DIR / layer_kb / modality / research_path.name

    target_path.parent.mkdir(parents=True, exist_ok=True)

    fm, body = build_frontmatter(research_path, layer_kb, modality, target_id)
    new_text = serialize_yaml(fm) + "\n" + body

    info = {
        "modality": modality,
        "layer": layer_kb,
        "source": str(research_path.relative_to(KB_ROOT)),
        "target": str(target_path.relative_to(KB_ROOT)),
        "id": target_id,
        "type": fm["type"],
        "name": fm["name"][:60],
    }
    if not dry_run:
        target_path.write_text(new_text, encoding="utf-8")
        info["status"] = "wrote"
    else:
        info["status"] = "would_write"
    return info


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--modality", choices=list(MODALITIES.keys()), help="restrict to one modality")
    args = parser.parse_args()
    if not args.dry_run and not args.apply:
        sys.stderr.write("Specify --dry-run or --apply\n")
        return 2
    dry = args.dry_run

    targets = [args.modality] if args.modality else list(MODALITIES.keys())

    grand_total = 0
    for modality in targets:
        files_by_layer = find_files(modality)
        total = sum(len(fs) for fs in files_by_layer.values())
        print(f"\n═══ {modality} — {total} cards ═══")

        for layer, files in files_by_layer.items():
            if not files:
                continue
            print(f"\n── {layer} ({len(files)}) ──")
            for f in files:
                info = promote_one(f, layer, modality, dry)
                marker = "would write" if dry else "✓"
                print(f"  {marker:12s} {info['target']:65s} [{info['type']}]")
            grand_total += len(files)

    print()
    print(f"{'(dry-run) Would write' if dry else 'Wrote'} {grand_total} cards across {len(targets)} modality/-ies")
    return 0


if __name__ == "__main__":
    sys.exit(main())
