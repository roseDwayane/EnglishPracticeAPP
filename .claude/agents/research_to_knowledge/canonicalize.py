#!/usr/bin/env python3
"""
Full canonical rename: flatten modality subfolders + assign canonical IDs.

Plan
----
  Points:   modality cards & LLM stubs → P{NN}_<original_stem>
            (LLM existing P01-P30 unchanged)
  Planes:   modality Planes → F{NN}_<modality>_<descriptive>
            (LLM existing F01-F07 unchanged)
  Lines:    modality Lines → {prefix}{NN}_<modality>_<descriptive>
            (where prefix = D/E/A/L/H/Dep based on relation_type)
  Body:     untouched (already canonical)

Wiki-link rewriting
-------------------
  Body refs:     [[CLIP]] → [[P31_CLIP|CLIP]]  (Obsidian alias-link form)
  FM list refs:  related_planes: [Plane_1] → related_planes: [F08_LVM_...]
  Aliases:       old natural name added to frontmatter `aliases` field

File operations
---------------
  Each card is read, mutated, and written to its NEW path.
  Old path is then overwritten with a 1-line redirect comment so it doesn't
  pollute KB but still exists (workspace can't rm files reliably from this
  session — user can clean up later).

Usage
-----
  python3 canonicalize.py --dry-run   # show mapping + diff sample
  python3 canonicalize.py --apply     # execute
"""
from __future__ import annotations
import argparse
import re
import sys
from collections import defaultdict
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

KB = KB_ROOT / "Knowledge"

# Reuse serializer
sys.path.insert(0, str(KB_ROOT / ".claude" / "agents" / "research_to_knowledge"))
from promote import serialize_yaml, parse_frontmatter  # noqa: E402

# ============================================================================
# Build rename plan
# ============================================================================

WIKI_LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#([^\]|]+))?(?:\|([^\]]+))?\]\]")


def parse_existing_ids(layer_dir: Path, prefix: str) -> int:
    """Return next available numeric ID for the given prefix (e.g., P, F, D)."""
    used = set()
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)_")
    for p in layer_dir.rglob("*.md"):
        m = pattern.match(p.stem)
        if m:
            used.add(int(m.group(1)))
    return max(used) + 1 if used else 1


def build_rename_plan() -> tuple[dict, dict]:
    """Return (path_to_path mapping, name_to_new_id mapping)."""
    path_renames = {}
    name_to_id = {}

    # ─── Points ───
    points_dir = KB / "10-Points"
    next_p = parse_existing_ids(points_dir, "P")

    # Collect Point candidates in order: LLM stubs, LVM, LSM, LEM
    # (LLM stubs = files in 10-Points root that don't already have P-prefix and aren't P_BAD test)
    candidates = []
    for p in sorted(points_dir.glob("*.md")):
        if p.name.startswith("_") or p.name.startswith("."):
            continue
        if re.match(r"^P\d+_", p.stem):
            continue  # already canonical
        if p.stem.startswith("P_"):
            continue  # P_BAD test artifact
        candidates.append(("LLM_stub", p))
    for mod in ["LVM", "LSM", "LEM"]:
        sub = points_dir / mod
        if sub.exists():
            for p in sorted(sub.glob("*.md")):
                if not p.name.startswith("_"):
                    candidates.append((mod, p))

    for source, p in candidates:
        new_id = f"P{next_p:02d}_{p.stem}"
        new_path = points_dir / f"{new_id}.md"
        path_renames[p] = new_path
        name_to_id[p.stem] = new_id
        next_p += 1

    # ─── Planes ───
    planes_dir = KB / "30-Planes"
    next_f = parse_existing_ids(planes_dir, "F")
    for mod in ["LVM", "LSM", "LEM"]:
        sub = planes_dir / mod
        if sub.exists():
            for p in sorted(sub.glob("*.md")):
                if p.name.startswith("_"): continue
                # Build descriptive part by stripping "Plane[-_][A-Z\d][-_]" prefix
                stem = p.stem
                desc = re.sub(r"^Plane[-_][A-Z\d][-_]", "", stem)
                desc = re.sub(r"[\s\-]+", "_", desc)
                desc = re.sub(r"_+", "_", desc).strip("_")
                new_id = f"F{next_f:02d}_{mod}_{desc}"
                new_path = planes_dir / f"{new_id}.md"
                path_renames[p] = new_path
                name_to_id[p.stem] = new_id
                next_f += 1

    # ─── Lines ───
    lines_dir = KB / "20-Lines"
    # Parse next number for each prefix
    prefix_next = {}
    for prefix in ["D", "E", "A", "L", "H", "Dep"]:
        prefix_next[prefix] = parse_existing_ids(lines_dir, prefix)

    rt_to_prefix = {
        "debate": "D", "evolution": "E", "analogy": "A",
        "causal": "L", "hierarchy": "H", "dependency": "Dep",
    }

    for mod in ["LVM", "LSM", "LEM"]:
        sub = lines_dir / mod
        if not sub.exists(): continue
        for p in sorted(sub.glob("*.md")):
            if p.name.startswith("_"): continue
            text = p.read_text(encoding="utf-8")
            fm, _ = parse_frontmatter(text)
            relation_type = (fm.get("relation_type") if fm else None) or "causal"
            prefix = rt_to_prefix.get(relation_type, "L")
            n = prefix_next[prefix]
            prefix_next[prefix] += 1
            # Descriptive part
            stem = p.stem
            desc = re.sub(r"^(Debate|Analogy|Evolution|Causal|Hierarchy|Dependency|Loop|Pattern)[-_]", "", stem)
            desc = re.sub(r"-Lines$", "", desc)
            desc = re.sub(r"[\s\-]+", "_", desc)
            desc = re.sub(r"_+", "_", desc).strip("_")
            if not desc:
                desc = stem.replace("-", "_")
            new_id = f"{prefix}{n:02d}_{mod}_{desc}"
            new_path = lines_dir / f"{new_id}.md"
            path_renames[p] = new_path
            name_to_id[p.stem] = new_id

    return path_renames, name_to_id


# ============================================================================
# Wiki-link rewriting
# ============================================================================

def rewrite_wiki_links_in_text(text: str, name_to_id: dict) -> str:
    """In body text, replace [[OldName]] / [[OldName|alias]] → [[NewID|OldName]]."""
    def replace(m):
        target = m.group(1)
        anchor = m.group(2)  # after #
        existing_alias = m.group(3)  # after |
        if target in name_to_id:
            new_id = name_to_id[target]
            display = existing_alias if existing_alias else target
            anchor_part = f"#{anchor}" if anchor else ""
            return f"[[{new_id}{anchor_part}|{display}]]"
        return m.group(0)  # unchanged
    return WIKI_LINK_RE.sub(replace, text)


def rewrite_fm_refs(fm: dict, name_to_id: dict) -> dict:
    """Replace old IDs in frontmatter list/string fields with new IDs."""
    REL_FIELDS = ["parent", "parts", "depends_on", "caused_by", "causes",
                  "related_lines", "related_planes", "related_body",
                  "endpoints", "member_points", "adjacent_planes", "modules"]
    for fld in REL_FIELDS:
        v = fm.get(fld)
        if isinstance(v, list):
            fm[fld] = [name_to_id.get(str(x), str(x)) if x else x for x in v]
        elif isinstance(v, str) and v:
            fm[fld] = name_to_id.get(v, v)
    return fm


# ============================================================================
# Per-card transformation
# ============================================================================

def transform_card(
    old_path: Path,
    new_path: Path,
    name_to_id: dict,
) -> str:
    """Read old_path, build new content, return text."""
    text = old_path.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    if fm is None:
        # No frontmatter — leave content; just rewrite wiki-links
        return rewrite_wiki_links_in_text(text, name_to_id)

    new_id = new_path.stem
    old_id = fm.get("id", old_path.stem)
    old_stem = old_path.stem

    # 1. Update id
    fm["id"] = new_id

    # 2. Add old name(s) to aliases
    aliases = list(fm.get("aliases") or [])
    for old_name in [old_stem, old_id]:
        if old_name and old_name != new_id and old_name not in aliases:
            aliases.append(str(old_name))
    if aliases:
        fm["aliases"] = aliases

    # 3. Rewrite frontmatter relationship references
    fm = rewrite_fm_refs(fm, name_to_id)

    # 4. Rewrite wiki-links in body
    new_body = rewrite_wiki_links_in_text(body, name_to_id)

    return serialize_yaml(fm) + "\n" + new_body


def transform_unrenamed_card(p: Path, name_to_id: dict) -> str | None:
    """For cards NOT being renamed, still update wiki-links + fm refs.
    Return new text if changed, else None."""
    text = p.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    if fm is None:
        new_text = rewrite_wiki_links_in_text(text, name_to_id)
        return new_text if new_text != text else None
    fm = rewrite_fm_refs(dict(fm), name_to_id)
    new_body = rewrite_wiki_links_in_text(body, name_to_id)
    new_text = serialize_yaml(fm) + "\n" + new_body
    return new_text if new_text != text else None


# ============================================================================
# Main
# ============================================================================

def all_cards() -> list[Path]:
    out = []
    for layer in ["10-Points", "20-Lines", "30-Planes", "40-Body", "_MOC"]:
        d = KB / layer
        if d.exists():
            for p in d.rglob("*.md"):
                if not p.name.startswith("_"):
                    out.append(p)
    for meta in ["_META.md", "BLUEPRINT.md", "CHANGELOG.md", "_LAB.md"]:
        p = KB / meta
        if p.exists():
            out.append(p)
    return sorted(set(out))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--samples", type=int, default=3, help="show N renames per layer")
    args = parser.parse_args()
    if not args.dry_run and not args.apply:
        sys.stderr.write("Specify --dry-run or --apply\n")
        return 2
    dry = args.dry_run

    print("═" * 70)
    print(" Canonical rename plan")
    print("═" * 70)

    path_renames, name_to_id = build_rename_plan()
    print(f"  Total renames: {len(path_renames)}")

    # Show samples
    for layer in ["10-Points", "20-Lines", "30-Planes"]:
        layer_renames = [(o, n) for o, n in path_renames.items() if layer in str(o)]
        print(f"\n─── {layer}: {len(layer_renames)} renames (showing first {args.samples}) ───")
        for old, new in layer_renames[:args.samples]:
            print(f"  {old.relative_to(KB)}")
            print(f"     → {new.relative_to(KB)}")
        if len(layer_renames) > args.samples:
            print(f"  ... ({len(layer_renames) - args.samples} more)")

    if dry:
        # Show wiki-link rewrite sample
        print(f"\n─── Wiki-link rewrite sample (first card with rewrites) ───")
        for p in all_cards()[:30]:
            text = p.read_text(encoding="utf-8")
            new_text = rewrite_wiki_links_in_text(text, name_to_id)
            if new_text != text:
                # Show first 3 changed lines
                for line, nline in zip(text.splitlines(), new_text.splitlines()):
                    if line != nline:
                        print(f"  {p.relative_to(KB)}:")
                        print(f"     - {line[:90]}")
                        print(f"     + {nline[:90]}")
                        break
                break
        return 0

    # ─── Apply ───
    print("\n═" * 70)
    print(" Applying ")
    print("═" * 70)

    # Phase A: write transformed renamed cards to NEW paths
    print("\n[A] Writing renamed cards to new paths...")
    written_new = 0
    for old_path, new_path in path_renames.items():
        new_text = transform_card(old_path, new_path, name_to_id)
        new_path.parent.mkdir(parents=True, exist_ok=True)
        new_path.write_text(new_text, encoding="utf-8")
        written_new += 1
    print(f"    Wrote {written_new} files")

    # Phase B: update wiki-links in cards that were NOT renamed
    print("\n[B] Updating wiki-links in non-renamed cards...")
    renamed_old = set(path_renames.keys())
    renamed_new = set(path_renames.values())
    updated = 0
    for p in all_cards():
        if p in renamed_old or p in renamed_new:
            continue  # skip
        new_text = transform_unrenamed_card(p, name_to_id)
        if new_text is not None:
            p.write_text(new_text, encoding="utf-8")
            updated += 1
    print(f"    Updated {updated} cards")

    # Phase C: neutralize old paths (overwrite with redirect comments)
    print("\n[C] Neutralizing old paths (overwrite-only; rm not available)...")
    neutralized = 0
    for old_path, new_path in path_renames.items():
        if old_path.exists():
            redirect = (
                f"<!--\n"
                f"This file was renamed during canonical rename to:\n"
                f"  {new_path.relative_to(KB_ROOT)}\n"
                f"\n"
                f"You can safely delete this stub file from your file manager.\n"
                f"-->\n"
            )
            try:
                old_path.write_text(redirect, encoding="utf-8")
                neutralized += 1
            except Exception as e:
                print(f"    ⚠ couldn't neutralize {old_path}: {e}")
    print(f"    Neutralized {neutralized} old files")

    print("\n✓ Canonical rename complete.")
    print(f"  Total mappings: {len(name_to_id)}")
    print(f"  Renamed cards: {written_new}")
    print(f"  Wiki-link-only updates: {updated}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
