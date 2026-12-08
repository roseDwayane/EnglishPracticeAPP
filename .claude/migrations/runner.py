#!/usr/bin/env python3
"""
Migration runner — main CLI for the schema migration framework (M1.5).

Discovers `NNN_*.py` migration modules in this directory, lets you preview /
apply them forward and backward, and provides a status overview of the KB.

Subcommands
-----------
  status              Show schema_version distribution across all KB cards
  list                List registered migrations (sorted by NNN)
  forward             Run forward migrations (--dry-run / --card / --to)
  inverse             Run inverse migrations (--dry-run / --card / --to)
  template NNN NAME   Scaffold a new migration file

Examples
--------
  python3 runner.py status
  python3 runner.py list
  python3 runner.py forward --dry-run
  python3 runner.py forward --card 20_Knowledge/10-Points/P01_Transformer.md
  python3 runner.py forward --to 1.0
  python3 runner.py inverse --dry-run --to 0.0
  python3 runner.py template 002 rename_lineage_to_inspired_by

Per BLUEPRINT.md §2.5.
"""
from __future__ import annotations
import argparse
import importlib.util
import re
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Callable

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from _card import Card, parse_version, version_lt, version_eq  # noqa: E402

# ────────── Locate KB root ──────────

KB_ROOT = None
for parent in [SCRIPT_DIR, *SCRIPT_DIR.parents]:
    if (parent / "Knowledge" / "_META.md").exists():
        KB_ROOT = parent
        break
if KB_ROOT is None:
    sys.stderr.write(f"ERROR: cannot locate KB root from {SCRIPT_DIR}\n")
    sys.exit(2)

KNOWLEDGE_DIR = KB_ROOT / "Knowledge"
BACKUP_DIR = SCRIPT_DIR / ".backup"

# ────────── Current target schema version (read from _META.md) ──────────

def get_meta_schema_version() -> str:
    meta = KNOWLEDGE_DIR / "_META.md"
    text = meta.read_text(encoding="utf-8")
    m = re.search(r'^schema_version:\s*"?([\d.]+)"?', text, re.MULTILINE)
    return m.group(1) if m else "1.0"

CURRENT_VERSION = get_meta_schema_version()

# ────────── Migration discovery & loading ──────────

class Migration:
    def __init__(self, path: Path):
        self.path = path
        self.number = int(path.name[:3])
        spec = importlib.util.spec_from_file_location(path.stem, path)
        self.module = importlib.util.module_from_spec(spec)
        # Provide _card module access for migration to import
        sys.modules.setdefault("_card", sys.modules.get("_card") or _import_card_module())
        spec.loader.exec_module(self.module)

    @property
    def from_version(self) -> str:
        return getattr(self.module, "from_version", "0.0")

    @property
    def to_version(self) -> str:
        return getattr(self.module, "to_version", "1.0")

    @property
    def description(self) -> str:
        return getattr(self.module, "description", "(no description)")

    def applies_to(self, card: Card) -> bool:
        fn = getattr(self.module, "applies_to", None)
        return bool(fn and fn(card))

    def forward(self, card: Card) -> None:
        fn = getattr(self.module, "forward", None)
        if fn:
            fn(card)

    def inverse(self, card: Card) -> None:
        fn = getattr(self.module, "inverse", None)
        if fn:
            fn(card)


def _import_card_module():
    import _card
    return _card


def discover_migrations() -> list[Migration]:
    paths = sorted(SCRIPT_DIR.glob("[0-9][0-9][0-9]_*.py"))
    return [Migration(p) for p in paths]


# ────────── KB card discovery ──────────

def get_all_cards() -> list[Path]:
    paths = []
    EXCLUDE = {"LVM", "LSM", "LEM"}
    for sub in ["10-Points", "20-Lines", "30-Planes", "40-Body", "_MOC"]:
        d = KNOWLEDGE_DIR / sub
        if d.exists():
            for p in d.rglob("*.md"):
                if p.name.startswith("_"):
                    continue
                if any(part in EXCLUDE for part in p.parts):
                    continue
                paths.append(p)
    for meta_file in ["_META.md", "BLUEPRINT.md", "CHANGELOG.md", "_LAB.md"]:
        p = KNOWLEDGE_DIR / meta_file
        if p.exists():
            paths.append(p)
    return sorted(paths)


def load_cards_safely() -> tuple[list[Card], list[tuple[Path, str]]]:
    cards, errors = [], []
    for p in get_all_cards():
        # Skip neutralized redirect files (HTML comment-only, no frontmatter)
        try:
            text = p.read_text(encoding="utf-8")
            if text.lstrip().startswith("<!--"):
                continue
        except Exception:
            pass
        try:
            cards.append(Card.from_file(p))
        except Exception as e:
            errors.append((p, str(e)))
    return cards, errors

# ────────── Subcommands ──────────

def cmd_status(args) -> int:
    cards, errors = load_cards_safely()
    print(f"Schema target: {CURRENT_VERSION}")
    print(f"Cards loaded:  {len(cards)} ({len(errors)} errors)")
    print()
    counter = Counter(c.schema_version() or "(missing)" for c in cards)
    for v, n in sorted(counter.items()):
        marker = " ✓" if v == CURRENT_VERSION else " ✗" if v == "(missing)" else " ⚠"
        print(f"  {v:<15s} {n:4d} cards{marker}")
    if errors:
        print()
        print("Parse errors:")
        for p, msg in errors:
            print(f"  {p.relative_to(KB_ROOT)}: {msg}")
    return 0


def cmd_list(args) -> int:
    migrations = discover_migrations()
    if not migrations:
        print("(no migrations registered)")
        return 0
    print(f"{'#':<5}{'from':<8}{'to':<8}{'description'}")
    print("─" * 60)
    for m in migrations:
        print(f"{m.number:03d}  {m.from_version:<8}{m.to_version:<8}{m.description}")
    return 0


def _run_direction(direction: str, args) -> int:
    """Common implementation of forward/inverse."""
    migrations = discover_migrations()
    if direction == "inverse":
        migrations = list(reversed(migrations))

    if args.card:
        card_paths = [Path(args.card).resolve()]
    else:
        card_paths = get_all_cards()

    target_version = args.to or (CURRENT_VERSION if direction == "forward" else "0.0")

    print(f"Migrating {direction} to v{target_version} ({'dry-run' if args.dry_run else 'apply'})")
    print(f"Cards considered: {len(card_paths)}")
    print()

    backup_dir = None
    if not args.dry_run:
        backup_dir = BACKUP_DIR / datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_dir.mkdir(parents=True, exist_ok=True)

    changed = []
    for cp in card_paths:
        try:
            card = Card.from_file(cp)
        except Exception as e:
            print(f"  ✗ {cp.relative_to(KB_ROOT)}: parse error: {e}")
            continue

        # Run all applicable migrations in sequence
        applied = []
        for m in migrations:
            current = card.schema_version()
            if direction == "forward":
                # Skip if already past this migration's to_version
                if not version_lt(current, m.to_version):
                    continue
                if not m.applies_to(card):
                    continue
                if version_lt(target_version, m.to_version):
                    continue
                m.forward(card)
                applied.append(f"{m.number:03d} {m.from_version}→{m.to_version}")
            else:  # inverse
                if version_lt(current, m.to_version) and not version_eq(current, m.to_version):
                    continue
                if not version_lt(target_version, m.from_version) and \
                   not version_eq(target_version, m.from_version):
                    continue
                m.inverse(card)
                applied.append(f"{m.number:03d} {m.to_version}→{m.from_version}")

        if applied:
            new_text = card.serialize()
            if new_text != card.raw_text:
                changed.append((cp, applied, card))

    if not changed:
        print("(no cards need migration)")
        return 0

    for cp, applied, card in changed:
        rel = cp.relative_to(KB_ROOT)
        print(f"  {'WOULD' if args.dry_run else '====='} migrate  {rel}")
        print(f"           applied: {', '.join(applied)}")
        print(f"           diff:    {card.diff_summary()}")
        if not args.dry_run:
            shutil.copy2(cp, backup_dir / cp.name)
            card.save()

    print()
    print(f"{'Would migrate' if args.dry_run else 'Migrated'}: {len(changed)} card(s)")
    if not args.dry_run:
        print(f"Backups: {backup_dir.relative_to(KB_ROOT) if backup_dir else '(none)'}")
    return 0


def cmd_forward(args) -> int:
    return _run_direction("forward", args)


def cmd_inverse(args) -> int:
    return _run_direction("inverse", args)


def cmd_template(args) -> int:
    number = args.number.zfill(3)
    name = re.sub(r"[^a-z0-9_]", "_", args.name.lower())
    target = SCRIPT_DIR / f"{number}_{name}.py"
    if target.exists():
        print(f"ERROR: {target} already exists", file=sys.stderr)
        return 1
    nice_name = name.replace("_", " ")
    template = f'''"""
Migration {number} — {nice_name}.

(Replace this docstring with what the migration does and why.)
"""
from __future__ import annotations

from_version = "1.0"
to_version = "1.1"
description = "{nice_name}"


def applies_to(card) -> bool:
    """Return True if this card needs this migration."""
    from _card import parse_version
    return parse_version(card.schema_version()) < (1, 1)


def forward(card) -> None:
    """Mutate card.frontmatter in place to to_version."""
    fm = card.frontmatter
    # TODO: implement the v{{from_version}} → v{{to_version}} transformation
    fm["schema_version"] = to_version


def inverse(card) -> None:
    """Mutate card.frontmatter in place back to from_version."""
    fm = card.frontmatter
    # TODO: implement the inverse transformation
    fm["schema_version"] = from_version
'''
    target.write_text(template, encoding="utf-8")
    print(f"✓ Created {target.relative_to(KB_ROOT)}")
    return 0

# ────────── CLI ──────────

def main() -> int:
    parser = argparse.ArgumentParser(description="Migration runner")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_status = sub.add_parser("status", help="Show schema_version distribution")
    p_status.set_defaults(func=cmd_status)

    p_list = sub.add_parser("list", help="List registered migrations")
    p_list.set_defaults(func=cmd_list)

    for direction in ("forward", "inverse"):
        p = sub.add_parser(direction, help=f"Run {direction} migrations")
        p.add_argument("--dry-run", action="store_true", help="preview without writing")
        p.add_argument("--card", help="single card path")
        p.add_argument("--to", help="target version (default: _META schema_version for forward, 0.0 for inverse)")
        p.set_defaults(func=cmd_forward if direction == "forward" else cmd_inverse)

    p_template = sub.add_parser("template", help="Scaffold a new migration")
    p_template.add_argument("number", help="3-digit migration number, e.g. 002")
    p_template.add_argument("name", help="snake_case description, e.g. rename_lineage")
    p_template.set_defaults(func=cmd_template)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
