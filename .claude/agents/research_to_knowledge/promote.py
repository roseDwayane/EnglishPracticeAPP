#!/usr/bin/env python3
"""
Research → Knowledge promotion script (M5 partial).

Adapts old-schema 10_Research/*/notes/knowledge_system/10-Points/*.md cards to
the canonical schema defined in 20_Knowledge/_META.md §2.1, then writes them to
20_Knowledge/10-Points/.

Old schema (pre-2026-05-04):
    ---
    name: ...
    description: ...
    type: point
    plane: A. Architecture     # letter-prefixed
    ---

New canonical schema (v1.0):
    --- (full canonical with schema_version, three-tier tags,
         depends_on/caused_by/causes, related_*, source/year/claim_type)

The script:
  1. Scans 10_Research/*/notes/knowledge_system/10-Points/P*.md
  2. Skips cards already present in 20_Knowledge/10-Points/
  3. Parses old frontmatter + body
  4. Extracts source/year/citation_key from "## 來源" section
  5. Extracts wiki-links from "## 啟發" to populate caused_by / causes
  6. Maps old `plane: A. Architecture` → related_planes: [F01_Architecture]
  7. Applies sensible defaults for asjc / cpc / domain / field / claim_type
  8. Writes to 20_Knowledge/10-Points/

Usage
-----
  python3 promote.py --dry-run     # preview the 25 cards to be promoted
  python3 promote.py --apply       # actually write
  python3 promote.py --apply --only P02_BERT,P04_RMSNorm  # subset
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

# =============================================================================
# Locate KB root
# =============================================================================

SCRIPT_DIR = Path(__file__).resolve().parent
KB_ROOT = None
for parent in [SCRIPT_DIR, *SCRIPT_DIR.parents]:
    if (parent / "Knowledge" / "_META.md").exists():
        KB_ROOT = parent
        break
if KB_ROOT is None:
    sys.stderr.write(f"ERROR: cannot locate KB root from {SCRIPT_DIR}\n")
    sys.exit(2)

KNOWLEDGE_POINTS_DIR = KB_ROOT / "Knowledge" / "10-Points"
RESEARCH_DIR = KB_ROOT / "Research"

# =============================================================================
# Mappings: old plane letter → new F-id
# =============================================================================

PLANE_MAP = {
    "A": ("F01_Architecture", "Architecture"),
    "B": ("F02_Scaling_Theory", "Scaling Theory"),
    "C": ("F03_Data_Engineering", "Data Engineering"),
    "D": ("F04_Training_Methodology", "Training Methodology"),
    "E": ("F05_Post-Training", "Post-Training"),
    "F": ("F06_Evaluation", "Evaluation"),
    "G": ("F07_Cross-Domain_Integration", "Cross-Domain Integration"),
}

# ASJC defaults by plane
ASJC_BY_PLANE = {
    "A": ([1702, 1706], ["AI", "CS-Apps"]),
    "B": ([1702, 1706, 2613], ["AI", "CS-Apps", "Statistics"]),
    "C": ([1702, 1706, 1710], ["AI", "CS-Apps", "Information-Systems"]),
    "D": ([1702, 1706], ["AI", "CS-Apps"]),
    "E": ([1702, 1706], ["AI", "CS-Apps"]),
    "F": ([1702, 1706, 2613], ["AI", "CS-Apps", "Statistics"]),
    "G": ([1702, 2805, 1711], ["AI", "Cognitive-Neuroscience", "Signal-Processing"]),
}

# CPC defaults by plane
CPC_BY_PLANE = {
    "A": (["G06N3/02", "G06N3/04"], ["neural-networks", "architecture"]),
    "B": (["G06N20/00"], ["machine-learning"]),
    "C": (["G06N20/00", "G06F16/00"], ["machine-learning", "data-storage"]),
    "D": (["G06N3/08", "G06N3/084"], ["learning-methods", "backprop"]),
    "E": (["G06N3/092"], ["reinforcement-learning"]),
    "F": (["G06N20/00"], ["machine-learning"]),
    "G": (["A61B5/372", "G06N3/02"], ["EEG-analysis", "neural-networks"]),
}

# Field defaults by plane
FIELD_BY_PLANE = {
    "A": ["NLP", "LLM"],
    "B": ["NLP", "LLM"],
    "C": ["NLP", "LLM"],
    "D": ["NLP", "LLM"],
    "E": ["NLP", "LLM", "RL"],
    "F": ["NLP", "LLM"],
    "G": ["BCI", "EEG", "LLM"],
}

DOMAIN_BY_PLANE = {
    "A": ["AI"],
    "B": ["AI"],
    "C": ["AI"],
    "D": ["AI"],
    "E": ["AI"],
    "F": ["AI"],
    "G": ["AI", "Neuroscience"],
}

# Tag defaults — mostly inherit from name keywords
DEFAULT_TAGS = ["LLM", "foundation-model"]

# =============================================================================
# Parsing helpers
# =============================================================================

WIKI_LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
SOURCE_AUTHOR_RE = re.compile(r"^\s*-\s*作者[::]\s*(.+?)(?:[(\(](.+?)[)\)])?\s*$", re.MULTILINE)
SOURCE_YEAR_RE = re.compile(r"^\s*-\s*年份[::](.+)$", re.MULTILINE)
SOURCE_KEY_RE = re.compile(r"`([A-Za-z][A-Za-z0-9_\-]{3,})`")  # any backtick-wrapped alphanumeric ≥4 chars
SOURCE_VENUE_RE = re.compile(r"^\s*-\s*出處[::]\s*(.+?)$", re.MULTILINE)

def parse_frontmatter(text: str) -> tuple[dict | None, str]:
    """Return (frontmatter dict, remaining body text)."""
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.DOTALL)
    if not m:
        return None, text
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        return None, text
    body = text[m.end():]
    return fm, body

def get_section(body: str, heading: str) -> str:
    """Extract content of a markdown ## section by exact heading match."""
    pattern = re.compile(
        rf"^##\s+{re.escape(heading)}\s*$(.*?)(?=^##\s|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    m = pattern.search(body)
    return m.group(1).strip() if m else ""

def extract_source_metadata(body: str) -> tuple[str | None, int | None, str | None]:
    """Pull (citation_key, year, venue) from '## 來源' section."""
    src_section = get_section(body, "來源")
    if not src_section:
        return None, None, None

    # 1. Citation key — find all backtick-wrapped tokens, pick first with 4-digit year
    key = None
    for c in SOURCE_KEY_RE.findall(src_section):
        if re.search(r"\d{4}", c):
            key = c
            break

    # 2. Year — prefer year embedded in citation_key, else first year on 年份 line
    year = None
    year_match = SOURCE_YEAR_RE.search(src_section)
    if year_match:
        all_years = re.findall(r"\b(19\d{2}|20\d{2})\b", year_match.group(1))
        if all_years:
            year = int(all_years[0])
    if key:
        key_year_match = re.search(r"(19\d{2}|20\d{2})", key)
        if key_year_match:
            year = int(key_year_match.group(1))

    # 3. Venue
    venue_match = SOURCE_VENUE_RE.search(src_section)
    venue = venue_match.group(1).strip() if venue_match else None
    return key, year, venue

def extract_inspiration_links(body: str) -> tuple[list[str], list[str]]:
    """From '## 啟發' section, pull 被啟發 (caused_by) and 啟發了 (causes)."""
    insp = get_section(body, "啟發")
    if not insp:
        return [], []
    # Split into "被啟發" half and "啟發了" half
    parts = re.split(r"^\s*-?\s*\*\*啟發了\*\*[::]?", insp, maxsplit=1, flags=re.MULTILINE)
    before = parts[0]
    after = parts[1] if len(parts) > 1 else ""
    caused_by = [t for t in WIKI_LINK_RE.findall(before)]
    causes = [t for t in WIKI_LINK_RE.findall(after)]
    return caused_by, causes

def extract_relation_links(body: str) -> list[str]:
    """From '## 相關' section, pull all wiki-links (likely line/plane refs)."""
    rel = get_section(body, "相關")
    if not rel:
        return []
    return WIKI_LINK_RE.findall(rel)

def categorize_refs(refs: list[str]) -> tuple[list[str], list[str], list[str]]:
    """Split refs into (lines, planes, body) by ID prefix."""
    lines, planes, bodies = [], [], []
    for ref in refs:
        if ref.startswith(("D", "E", "A", "L", "H", "Dep")) and re.match(r"^[A-Z][a-z]*\d", ref):
            lines.append(ref)
        elif ref.startswith("F") and re.match(r"^F\d", ref):
            planes.append(ref)
        elif ref.startswith("B") and re.match(r"^B\d", ref):
            bodies.append(ref)
    return list(dict.fromkeys(lines)), list(dict.fromkeys(planes)), list(dict.fromkeys(bodies))

def infer_claim_type(body: str, name: str) -> str:
    """Heuristic: scaling laws → empirical, datasets → conceptual, methods → methodological."""
    lower = (body + " " + name).lower()
    if "scaling law" in lower or "emergent" in lower:
        return "empirical"
    if any(kw in name.lower() for kw in ["dataset", "corpus", "the pile", "fineweb", "dolma", "c4"]):
        return "conceptual"
    if "mixture-of-experts" in lower or any(kw in name.lower() for kw in ["mixture", "moe", "ensemble"]):
        return "conceptual"
    return "methodological"

def extract_tags(name: str, plane_letter: str, body: str) -> list[str]:
    """Generate tags from card name + plane + body keywords."""
    tags = ["LLM", "foundation-model"]
    name_lower = name.lower()
    body_lower = body.lower()
    keyword_tags = {
        "moe": "MoE",
        "attention": "attention",
        "rope": "position-encoding",
        "rmsnorm": "normalization",
        "swiglu": "activation",
        "gqa": "attention",
        "mla": "attention",
        "flashattention": "attention-efficiency",
        "scaling law": "scaling-law",
        "chinchilla": "scaling-law",
        "rlhf": "post-training",
        "rlvr": "post-training",
        "dpo": "post-training",
        "grpo": "post-training",
        "sft": "post-training",
        "deepseek": "MoE",
        "mixtral": "MoE",
        "switch": "MoE",
        "yarn": "long-context",
        "dualpipe": "distributed-training",
        "phi": "synthetic-data",
        "fineweb": "data-curation",
        "dolma": "data-curation",
        "the pile": "data-curation",
        "c4": "data-curation",
        "emergent": "emergence",
        "multi-stage": "training-pipeline",
        "eeg": "EEG",
        "labram": "EEG",
        "biot": "EEG",
    }
    # Most keyword tags only fire if name matches (much less polluting than body match).
    name_only_keywords = {"moe", "rope", "rmsnorm", "swiglu", "gqa", "mla", "flashattention",
                          "scaling law", "chinchilla", "rlhf", "rlvr", "dpo", "grpo", "sft",
                          "deepseek", "mixtral", "switch", "yarn", "dualpipe", "phi", "fineweb",
                          "dolma", "the pile", "c4", "emergent", "multi-stage",
                          "eeg", "labram", "biot"}
    for kw, tag in keyword_tags.items():
        if kw in name_lower:
            if tag not in tags:
                tags.append(tag)
        elif kw not in name_only_keywords and kw in body_lower[:500]:
            if tag not in tags:
                tags.append(tag)
    # Plane G specifically: add EEG/EEG-applicable
    if plane_letter == "G":
        for t in ["EEG", "EEG-applicable", "cross-domain"]:
            if t not in tags:
                tags.append(t)
    return tags

# =============================================================================
# Promotion logic
# =============================================================================

def build_canonical_frontmatter(
    old_fm: dict,
    body: str,
    card_id: str,
) -> dict:
    """Convert old frontmatter + body into new canonical schema."""
    name = old_fm.get("name", card_id)
    description = old_fm.get("description", "")
    plane_str = old_fm.get("plane", "")
    plane_letter = plane_str.split(".")[0].strip() if "." in plane_str else "A"
    plane_letter = plane_letter[:1] if plane_letter else "A"

    # Extract metadata
    citation_key, year, venue = extract_source_metadata(body)
    caused_by, causes = extract_inspiration_links(body)
    related_refs = extract_relation_links(body)
    related_lines, related_planes, related_bodies = categorize_refs(related_refs)

    # Augment related_planes with the plane derived from old `plane:` field
    if plane_letter in PLANE_MAP:
        plane_id, _ = PLANE_MAP[plane_letter]
        if plane_id not in related_planes:
            related_planes.insert(0, plane_id)

    # depends_on heuristic — every Point depends on P01_Transformer except P01 itself
    depends_on = []
    if card_id != "P01_Transformer":
        depends_on.append("P01_Transformer")
    # If body literally mentions "依賴 [[Pxx]]" or "depends on", capture those
    dep_pattern = re.compile(r"依賴.*?\[\[(P\d+_[^\]]+)\]\]")
    for m in dep_pattern.finditer(body):
        ref = m.group(1)
        if ref not in depends_on and ref != card_id:
            depends_on.append(ref)

    # Defaults by plane
    asjc, asjc_label = ASJC_BY_PLANE.get(plane_letter, ([1702, 1706], ["AI", "CS-Apps"]))
    cpc, cpc_label = CPC_BY_PLANE.get(plane_letter, (["G06N3/02"], ["neural-networks"]))
    domain = DOMAIN_BY_PLANE.get(plane_letter, ["AI"])
    field = FIELD_BY_PLANE.get(plane_letter, ["NLP", "LLM"])
    tags = extract_tags(name, plane_letter, body)

    # Default related_body
    if not related_bodies:
        related_bodies = ["B01_LLM_Training_System"]

    # Keep description short — strip newlines
    description = re.sub(r"\s+", " ", description).strip()

    # Filter wiki-link refs that look weird
    def clean_refs(refs):
        out = []
        for r in refs:
            r = r.strip()
            # Allow IDs like F05_Post-Training, P29_DeepSeek-R1-Zero, B01_LLM_Training_System
            if re.match(r"^[A-Za-z][A-Za-z0-9_\-]*$", r):
                out.append(r)
        return list(dict.fromkeys(out))

    fm = {
        "schema_version": "1.0",
        "id": card_id,
        "type": old_fm.get("type", "point"),
        "name": name,
        "description": description,
        # Three-tier tags
        "asjc": asjc,
        "asjc_label": asjc_label,
        "cpc": cpc,
        "cpc_label": cpc_label,
        "tags": tags,
        # Domain / field
        "domain": domain,
        "field": field,
        # Lifecycle
        "status": "stable",
        "created": str(date.today()),
        "updated": str(date.today()),
        # Short relations
        "parent": None,
        "parts": [],
        "depends_on": depends_on,
        "caused_by": clean_refs(caused_by),
        "causes": clean_refs(causes),
        # Cross-layer
        "related_lines": clean_refs(related_lines),
        "related_planes": clean_refs(related_planes),
        "related_body": clean_refs(related_bodies),
        # Point-specific
        "source": citation_key or "",
        "year": year or 0,
        "claim_type": infer_claim_type(body, name),
    }
    return fm

def serialize_yaml(fm: dict) -> str:
    """Serialize frontmatter dict to YAML, preserving key order and using flow-style for short lists."""
    lines = ["---"]
    # Preserve a specific order
    order = [
        "schema_version", "id", "type", "name", "description",
        "asjc", "asjc_label", "cpc", "cpc_label", "tags",
        "domain", "field",
        "status", "created", "updated",
        "parent", "parts", "depends_on", "caused_by", "causes",
        "related_lines", "related_planes", "related_body",
        "source", "year", "claim_type",
    ]
    seen = set()
    for k in order:
        if k not in fm:
            continue
        v = fm[k]
        seen.add(k)
        lines.append(format_field(k, v))
    # Anything else
    for k, v in fm.items():
        if k in seen:
            continue
        lines.append(format_field(k, v))
    lines.append("---")
    return "\n".join(lines)

def format_field(k: str, v) -> str:
    if v is None:
        return f"{k}:"
    if isinstance(v, list):
        if not v:
            return f"{k}: []"
        if all(isinstance(x, (int, float)) for x in v):
            return f"{k}: {list(v)!r}".replace("'", "")
        # String list — quote if needed
        formatted = [yaml_quote(str(x)) for x in v]
        return f"{k}: [{', '.join(formatted)}]"
    if isinstance(v, str):
        return f"{k}: {yaml_quote(v)}"
    if isinstance(v, (int, float)):
        return f"{k}: {v}"
    if isinstance(v, bool):
        return f"{k}: {str(v).lower()}"
    return f"{k}: {v!r}"

def yaml_quote(s: str) -> str:
    """Quote a string only if it contains special YAML characters."""
    if not s:
        return '""'
    if any(c in s for c in [':', '#', '"', "'", '\n', '@', '&', '*', '!', '|', '>', '?', '%', '`', '[', ']', '{', '}']) or s.strip() != s:
        return '"' + s.replace('"', '\\"') + '"'
    if s.lower() in {"yes", "no", "true", "false", "null", "~"}:
        return f'"{s}"'
    if re.match(r"^[\d\-+.]", s) and not re.match(r"^[A-Z]", s):
        # numeric-looking → quote (BUT P01_xxx starts with letter so it's fine)
        try:
            float(s)
            return f'"{s}"'
        except ValueError:
            pass
    return s

def promote_card(research_path: Path, target_path: Path, dry_run: bool = True) -> dict:
    """Promote a single card. Returns a dict describing the action taken."""
    text = research_path.read_text(encoding="utf-8")
    old_fm, body = parse_frontmatter(text)
    if old_fm is None:
        return {"status": "error", "error": "no frontmatter", "path": str(research_path)}

    card_id = research_path.stem
    new_fm = build_canonical_frontmatter(old_fm, body, card_id)
    new_text = serialize_yaml(new_fm) + "\n" + body

    info = {
        "status": "would_write" if dry_run else "wrote",
        "id": card_id,
        "name": new_fm["name"],
        "old_plane": old_fm.get("plane"),
        "new_plane_refs": new_fm["related_planes"],
        "depends_on": new_fm["depends_on"],
        "caused_by_count": len(new_fm["caused_by"]),
        "causes_count": len(new_fm["causes"]),
        "tags": new_fm["tags"],
        "source": new_fm["source"],
        "year": new_fm["year"],
        "claim_type": new_fm["claim_type"],
        "target": str(target_path.relative_to(KB_ROOT)),
        "lines": len(new_text.splitlines()),
    }
    if not dry_run:
        target_path.write_text(new_text, encoding="utf-8")
    return info

# =============================================================================
# CLI
# =============================================================================

def find_promotion_candidates() -> list[Path]:
    """Find all Research Points not yet in 20_Knowledge/10-Points/."""
    existing = {p.stem for p in KNOWLEDGE_POINTS_DIR.glob("P*.md")}
    out = []
    pattern = RESEARCH_DIR.glob("*/notes/knowledge_system/10-Points/P*.md")
    for p in sorted(pattern):
        if p.stem not in existing:
            out.append(p)
    return out

def main() -> int:
    parser = argparse.ArgumentParser(description="Research → Knowledge promotion (M5)")
    parser.add_argument("--dry-run", action="store_true", help="preview without writing")
    parser.add_argument("--apply", action="store_true", help="actually write to 20_Knowledge/")
    parser.add_argument("--only", help="comma-separated card IDs to promote (default: all candidates)")
    parser.add_argument("--verbose", action="store_true", help="print full info per card")
    args = parser.parse_args()

    if not args.dry_run and not args.apply:
        sys.stderr.write("Specify --dry-run or --apply\n")
        return 2

    candidates = find_promotion_candidates()
    if args.only:
        only = set(args.only.split(","))
        candidates = [c for c in candidates if c.stem in only]

    if not candidates:
        print("No promotion candidates found.")
        return 0

    print(f"{'(dry-run) ' if args.dry_run else ''}Promoting {len(candidates)} cards:")
    print()

    results = []
    for cand in candidates:
        target = KNOWLEDGE_POINTS_DIR / cand.name
        info = promote_card(cand, target, dry_run=args.dry_run)
        results.append(info)
        if info["status"] == "error":
            print(f"  ✗ {cand.name}: {info['error']}")
        else:
            tag_summary = ", ".join(info["tags"][:5]) + ("..." if len(info["tags"]) > 5 else "")
            print(f"  ✓ {info['id']:35s} → {info['target']}")
            if args.verbose:
                print(f"      old plane:   {info['old_plane']}")
                print(f"      new plane:   {info['new_plane_refs']}")
                print(f"      source/year: {info['source']} / {info['year']}")
                print(f"      claim_type:  {info['claim_type']}")
                print(f"      depends_on:  {info['depends_on']}")
                print(f"      caused_by:   {info['caused_by_count']} refs")
                print(f"      causes:      {info['causes_count']} refs")
                print(f"      tags:        [{tag_summary}]")
                print()

    print()
    succeeded = sum(1 for r in results if r["status"] in ("wrote", "would_write"))
    failed = sum(1 for r in results if r["status"] == "error")
    print(f"Summary: {succeeded} {'would-write' if args.dry_run else 'wrote'}, {failed} errors")
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
