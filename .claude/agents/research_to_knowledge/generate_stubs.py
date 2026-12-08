#!/usr/bin/env python3
"""
Phase 2C — generate stub Point cards for missing concepts.

For each concept referenced ≥3× but lacking a card, create a minimal stub:
  - status: draft  (so audit flags it as needing fill)
  - placed in modality subfolder based on majority of referrers
  - body has TODO sections for human/agent to fill

Usage: python3 generate_stubs.py --apply [--threshold N]
"""
from __future__ import annotations
import argparse
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required")

SCRIPT_DIR = Path(__file__).resolve().parent
KB_ROOT = None
for parent in [SCRIPT_DIR, *SCRIPT_DIR.parents]:
    if (parent / "Knowledge" / "_META.md").exists():
        KB_ROOT = parent
        break
if KB_ROOT is None:
    sys.exit("KB root not found")

sys.path.insert(0, str(KB_ROOT / ".claude" / "hooks"))
from validate import get_all_card_paths, WIKI_LINK_RE, get_internal_ids
sys.path.insert(0, str(KB_ROOT / ".claude" / "agents" / "research_to_knowledge"))
from promote import serialize_yaml

KNOWLEDGE_POINTS = KB_ROOT / "Knowledge" / "10-Points"


def normalize(s): return re.sub(r"[-_\s]+", "_", s.lower()).strip("_")


def find_missing_concepts(threshold: int = 3) -> list[dict]:
    """Return [{ref, count, modality_hint}, ...] sorted by count desc."""
    internal_ids = get_internal_ids()
    norm_ids = {normalize(i) for i in internal_ids}

    counts = defaultdict(int)
    sources = defaultdict(list)

    for p in get_all_card_paths():
        text = p.read_text(encoding="utf-8")
        body = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.DOTALL)
        fm_match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
        fm = yaml.safe_load(fm_match.group(1)) if fm_match else {}
        fm_refs = []
        if isinstance(fm, dict):
            for fld in ["parent", "parts", "depends_on", "caused_by", "causes",
                        "related_lines", "related_planes", "related_body",
                        "endpoints", "member_points", "adjacent_planes", "modules"]:
                v = fm.get(fld)
                if isinstance(v, list):
                    fm_refs.extend(str(x) for x in v if x)
        body_refs = WIKI_LINK_RE.findall(body)
        for r in set(body_refs) | set(fm_refs):
            if r in internal_ids:
                continue
            if normalize(r) in norm_ids:
                continue
            counts[r] += 1
            sources[r].append(str(p.relative_to(KB_ROOT)))

    out = []
    for ref, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        if n < threshold:
            continue
        # Skip non-concept refs
        if ref.startswith("GAP_"):
            continue
        if "/" in ref:  # path-style — should have been resolved already
            continue
        if ref.startswith("Plane ") and ":" in ref:
            continue  # plane aliases — should be added manually

        # Infer modality from majority of source paths
        mod_count = defaultdict(int)
        for s in sources[ref]:
            for mod in ["LVM", "LSM", "LEM"]:
                if f"/{mod}/" in s:
                    mod_count[mod] += 1
                    break
        if mod_count:
            modality = max(mod_count.items(), key=lambda kv: kv[1])[0]
        else:
            modality = "LLM"  # fallback (rare)

        out.append({"ref": ref, "count": n, "modality": modality})
    return out


def make_stub_id(ref: str) -> str:
    """Normalize concept name into a safe filename stem."""
    # Replace whitespace with underscore, keep ASCII letters/digits/-/_
    s = re.sub(r"\s+", "_", ref.strip())
    s = re.sub(r"[^A-Za-z0-9_\-]", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s


MODALITY_DEFAULTS = {
    "LLM":  {"asjc": [1702, 1706], "asjc_label": ["AI", "CS-Apps"], "domain": ["AI"], "field": ["LLM"], "tags": ["LLM"]},
    "LVM":  {"asjc": [1702, 1706, 1707], "asjc_label": ["AI", "CS-Apps", "Computer-Vision"], "domain": ["AI"], "field": ["LVM", "Computer-Vision"], "tags": ["LVM", "vision"]},
    "LSM":  {"asjc": [1702, 1706, 1711], "asjc_label": ["AI", "CS-Apps", "Signal-Processing"], "domain": ["AI"], "field": ["LSM", "Speech", "Audio"], "tags": ["LSM", "speech"]},
    "LEM":  {"asjc": [1702, 1706, 1711, 2805], "asjc_label": ["AI", "CS-Apps", "Signal-Processing", "Cognitive-Neuroscience"], "domain": ["AI", "Neuroscience"], "field": ["LEM", "EEG"], "tags": ["LEM", "EEG"]},
}


def build_stub(concept: dict) -> tuple[Path, str]:
    """Return (target_path, file_text) for a concept stub."""
    ref = concept["ref"]
    modality = concept["modality"]
    cfg = MODALITY_DEFAULTS.get(modality, MODALITY_DEFAULTS["LLM"])

    stub_id = make_stub_id(ref)

    if modality == "LLM":
        target_path = KNOWLEDGE_POINTS / f"{stub_id}.md"
    else:
        target_path = KNOWLEDGE_POINTS / modality / f"{stub_id}.md"

    aliases = []
    if stub_id != ref:
        aliases.append(ref)
    # Common variants
    if "_" in stub_id:
        with_spaces = stub_id.replace("_", " ")
        if with_spaces != ref and with_spaces != stub_id:
            aliases.append(with_spaces)

    fm = {
        "schema_version": "1.0",
        "id": stub_id,
        "type": "point",
        "name": ref,
        "description": f"(Stub auto-generated 2026-05-05; referenced {concept['count']}× in KB but not yet filled.)",
        "asjc": list(cfg["asjc"]),
        "asjc_label": list(cfg["asjc_label"]),
        "cpc": [],
        "cpc_label": [],
        "tags": list(cfg["tags"]) + ["stub", "needs-fill"],
        "domain": list(cfg["domain"]),
        "field": list(cfg["field"]),
        "status": "draft",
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
        "source": "",
        "year": 0,
        "claim_type": "methodological",
    }
    if aliases:
        fm["aliases"] = aliases

    body = f"""# {ref}

> **Stub** — 此卡為自動生成的 placeholder。被引用 {concept['count']} 次但尚無內容。
> 待手動或 paper-to-point subagent 填充。

## 來源
- 作者: TBD
- 年份: TBD
- 出處: TBD
- citation key: ``
- 連結: TBD

## 目的
TBD

## 核心主張(展開)
TBD

## 方法
TBD

## 發現
TBD

## 啟發
- **被啟發**: TBD
- **啟發了**: TBD
"""
    return target_path, serialize_yaml(fm) + "\n" + body


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--threshold", type=int, default=3, help="min reference count to stub (default 3)")
    args = parser.parse_args()

    if not args.dry_run and not args.apply:
        sys.stderr.write("Specify --dry-run or --apply\n")
        return 2

    candidates = find_missing_concepts(args.threshold)
    print(f"{'(dry-run) ' if args.dry_run else ''}Generating stubs for {len(candidates)} concepts (threshold ≥{args.threshold}×)")
    print()
    print(f"  {'count':>5}  {'modality':<8}  concept")
    print(f"  {'-' * 60}")
    for c in candidates:
        print(f"  {c['count']:>5}× {c['modality']:<8}  {c['ref']}")

    if args.dry_run:
        return 0

    for c in candidates:
        target, text = build_stub(c)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            print(f"  ⚠ skipped (already exists): {target.relative_to(KB_ROOT)}")
            continue
        target.write_text(text, encoding="utf-8")
    print()
    print(f"✓ Wrote stubs for {len(candidates)} concepts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
