#!/usr/bin/env python3
"""
Knowledge System weekly audit.

Implements BLUEPRINT.md §2.2.2 — 6 checks that scan the whole KB
to surface drift that on-save validator cannot catch:

  1. Orphan cards         — Points not referenced by any Plane/Line/Body
  2. Duplicate cards      — same source + year (likely duplicate Point)
  3. Stale cards          — updated > 6 months ago AND status: wip
  4. Vocabulary cleanup   — custom tags appearing < 3 times (consolidate?)
  5. Promotion candidates — mature content in 10_Research/*/notes/
  6. Schema version drift — cards lagging behind current _META schema_version

Output: .claude/hooks/audit-reports/<YYYY-MM-DD>.md

Usage
-----
  python3 audit.py                # write report to default location
  python3 audit.py --stdout       # also print to stdout
  python3 audit.py --json         # JSON output instead of markdown
  python3 audit.py --output PATH  # custom output path
"""

from __future__ import annotations
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("ERROR: PyYAML not installed.\n")
    sys.exit(2)

# Reuse logic from validate.py
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from validate import (  # noqa: E402
    KB_ROOT, KNOWLEDGE_DIR, RESEARCH_DIR,
    CURRENT_SCHEMA_VERSION,
    parse_frontmatter, get_all_card_paths, WIKI_LINK_RE,
)

# =============================================================================
# Audit data structures
# =============================================================================

@dataclass
class CardInfo:
    path: Path
    fm: dict
    body: str

@dataclass
class AuditReport:
    timestamp: str
    kb_root: str
    files_total: int
    orphans: list[dict] = field(default_factory=list)
    duplicates: list[dict] = field(default_factory=list)
    stale: list[dict] = field(default_factory=list)
    rare_tags: list[dict] = field(default_factory=list)
    promotion_candidates: list[dict] = field(default_factory=list)
    schema_drift: list[dict] = field(default_factory=list)

# =============================================================================
# Helpers
# =============================================================================

def load_all_cards() -> list[CardInfo]:
    cards = []
    for p in get_all_card_paths(include_templates=False):
        try:
            text = p.read_text(encoding="utf-8")
            fm, _ = parse_frontmatter(text)
            if fm is None:
                continue
            body = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.DOTALL)
            cards.append(CardInfo(path=p, fm=fm, body=body))
        except Exception:
            continue
    return cards

def collect_all_references(cards: list[CardInfo]) -> dict[str, set[str]]:
    """For each card ID, return the set of card IDs that reference it."""
    ref_to_referrers: dict[str, set[str]] = defaultdict(set)
    for c in cards:
        cid = str(c.fm.get("id", c.path.stem))
        # Body wiki-links
        body_refs = set(WIKI_LINK_RE.findall(c.body))
        # Frontmatter relationship fields
        fm_refs = set()
        for fld in ["parent", "parts", "depends_on", "caused_by", "causes",
                    "related_lines", "related_planes", "related_body",
                    "endpoints", "member_points", "adjacent_planes", "modules"]:
            v = c.fm.get(fld)
            if isinstance(v, list):
                fm_refs.update(str(x) for x in v if x)
            elif isinstance(v, str) and v:
                fm_refs.add(v)
        for ref in body_refs | fm_refs:
            if ref != cid:
                ref_to_referrers[ref].add(cid)
    return ref_to_referrers

# =============================================================================
# Audit checks
# =============================================================================

def check_orphans(cards: list[CardInfo], ref_to_referrers: dict[str, set[str]]) -> list[dict]:
    """Points not referenced by anyone (no incoming wiki-link or frontmatter ref)."""
    orphans = []
    for c in cards:
        if c.fm.get("type") != "point":
            continue
        cid = str(c.fm.get("id", c.path.stem))
        if not ref_to_referrers.get(cid):
            orphans.append({
                "id": cid,
                "path": str(c.path.relative_to(KB_ROOT)),
                "name": c.fm.get("name", ""),
                "status": c.fm.get("status", "?"),
            })
    return orphans

def check_duplicates(cards: list[CardInfo]) -> list[dict]:
    """Cards with same (source, year) — likely duplicate Points."""
    by_key: dict[tuple, list[CardInfo]] = defaultdict(list)
    for c in cards:
        if c.fm.get("type") != "point":
            continue
        src = c.fm.get("source")
        yr = c.fm.get("year")
        if src and yr:
            by_key[(str(src), int(yr))].append(c)
    out = []
    for (src, yr), group in by_key.items():
        if len(group) > 1:
            out.append({
                "source": src,
                "year": yr,
                "cards": [
                    {"id": str(c.fm.get("id", c.path.stem)),
                     "path": str(c.path.relative_to(KB_ROOT))}
                    for c in group
                ],
            })
    return out

def check_stale(cards: list[CardInfo], months: int = 6) -> list[dict]:
    """status: wip AND updated > months ago."""
    threshold = datetime.now() - timedelta(days=30 * months)
    stale = []
    for c in cards:
        if c.fm.get("status") != "wip":
            continue
        upd = c.fm.get("updated")
        if upd is None:
            continue
        try:
            upd_dt = upd if isinstance(upd, datetime) else datetime.fromisoformat(str(upd))
        except (ValueError, TypeError):
            continue
        if upd_dt < threshold:
            stale.append({
                "id": str(c.fm.get("id", c.path.stem)),
                "path": str(c.path.relative_to(KB_ROOT)),
                "updated": str(upd),
                "days_stale": (datetime.now() - upd_dt).days,
            })
    return stale

def check_rare_tags(cards: list[CardInfo], threshold: int = 3) -> list[dict]:
    """Custom tags appearing < threshold times — candidates for consolidation."""
    counter: Counter[str] = Counter()
    for c in cards:
        tags = c.fm.get("tags") or []
        if isinstance(tags, list):
            counter.update(str(t) for t in tags if t)
    rare = [
        {"tag": t, "count": n,
         "appears_in": [
             str(c.path.relative_to(KB_ROOT))
             for c in cards
             if t in (c.fm.get("tags") or [])
         ]}
        for t, n in sorted(counter.items(), key=lambda x: x[1])
        if n < threshold
    ]
    return rare

def check_promotion_candidates() -> list[dict]:
    """Look in 10_Research/*/notes/knowledge_system/10-Points/ for cards
    that could be promoted to 20_Knowledge/10-Points/.

    Heuristic: any .md card in Research that has the old or new schema and
    isn't already mirrored in Knowledge.
    """
    if not RESEARCH_DIR.exists():
        return []
    knowledge_ids = set()
    for p in (KNOWLEDGE_DIR / "10-Points").glob("P*.md"):
        knowledge_ids.add(p.stem)

    candidates = []
    research_pattern = RESEARCH_DIR.glob("*/notes/knowledge_system/10-Points/P*.md")
    for p in sorted(research_pattern):
        if p.stem in knowledge_ids:
            continue  # already promoted
        try:
            text = p.read_text(encoding="utf-8")
            fm, _ = parse_frontmatter(text)
            name = fm.get("name", p.stem) if fm else p.stem
        except Exception:
            name = p.stem
        candidates.append({
            "id": p.stem,
            "name": name,
            "research_path": str(p.relative_to(KB_ROOT)),
            "target_path": f"20_Knowledge/10-Points/{p.name}",
        })
    return candidates

def check_schema_drift(cards: list[CardInfo]) -> list[dict]:
    """Cards with schema_version != CURRENT_SCHEMA_VERSION."""
    drift = []
    for c in cards:
        sv = c.fm.get("schema_version")
        if sv is None or str(sv) != CURRENT_SCHEMA_VERSION:
            drift.append({
                "id": str(c.fm.get("id", c.path.stem)),
                "path": str(c.path.relative_to(KB_ROOT)),
                "card_schema_version": str(sv) if sv is not None else "(missing)",
                "current_schema_version": CURRENT_SCHEMA_VERSION,
            })
    return drift

# =============================================================================
# Main audit
# =============================================================================

def run_audit() -> AuditReport:
    cards = load_all_cards()
    refs = collect_all_references(cards)

    return AuditReport(
        timestamp=datetime.now().isoformat(timespec="seconds"),
        kb_root=str(KB_ROOT),
        files_total=len(cards),
        orphans=check_orphans(cards, refs),
        duplicates=check_duplicates(cards),
        stale=check_stale(cards),
        rare_tags=check_rare_tags(cards),
        promotion_candidates=check_promotion_candidates(),
        schema_drift=check_schema_drift(cards),
    )

# =============================================================================
# Markdown rendering
# =============================================================================

def render_markdown(report: AuditReport) -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    md = []
    md.append(f"# Knowledge System Audit — {today}")
    md.append("")
    md.append(f"> 自動產出於 `{report.timestamp}`")
    md.append(f"> KB root: `{report.kb_root}`")
    md.append(f"> 檢查總卡數: **{report.files_total}**")
    md.append(f"> Schema version: `{CURRENT_SCHEMA_VERSION}`")
    md.append("")

    # Health summary
    issue_counts = {
        "orphans": len(report.orphans),
        "duplicates": len(report.duplicates),
        "stale": len(report.stale),
        "rare_tags": len(report.rare_tags),
        "schema_drift": len(report.schema_drift),
    }
    candidates = len(report.promotion_candidates)
    total_issues = sum(issue_counts.values())
    md.append("## 健康摘要")
    md.append("")
    md.append("| 檢查項 | 數量 |")
    md.append("|---|---|")
    for k, v in issue_counts.items():
        md.append(f"| {k} | {v} |")
    md.append(f"| promotion_candidates | {candidates} |")
    md.append("")
    md.append(f"**總警示**:{total_issues} 個議題 + {candidates} 張可 promote")
    md.append("")

    # 1. Orphans
    md.append("## 1. 孤立卡(沒被引用的 Point)")
    md.append("")
    if not report.orphans:
        md.append("✓ 無孤立卡")
    else:
        md.append("| ID | 名稱 | status | path |")
        md.append("|---|---|---|---|")
        for o in report.orphans:
            md.append(f"| `{o['id']}` | {o['name']} | {o['status']} | `{o['path']}` |")
    md.append("")

    # 2. Duplicates
    md.append("## 2. 重複卡(同 source + year)")
    md.append("")
    if not report.duplicates:
        md.append("✓ 無重複")
    else:
        for d in report.duplicates:
            md.append(f"- **{d['source']} / {d['year']}**:")
            for c in d['cards']:
                md.append(f"  - `{c['id']}` at `{c['path']}`")
    md.append("")

    # 3. Stale
    md.append("## 3. 過期卡(updated > 6 個月 AND status: wip)")
    md.append("")
    if not report.stale:
        md.append("✓ 無過期卡")
    else:
        md.append("| ID | days stale | updated | path |")
        md.append("|---|---|---|---|")
        for s in report.stale:
            md.append(f"| `{s['id']}` | {s['days_stale']} | {s['updated']} | `{s['path']}` |")
    md.append("")

    # 4. Rare tags
    md.append("## 4. 罕用 tag(出現 < 3 次,可考慮合併)")
    md.append("")
    if not report.rare_tags:
        md.append("✓ 所有 custom tag 都出現 ≥ 3 次")
    else:
        md.append("| tag | count | appears in |")
        md.append("|---|---|---|")
        for r in report.rare_tags[:30]:
            paths = ", ".join(r['appears_in'][:3])
            if len(r['appears_in']) > 3:
                paths += f" ...(+{len(r['appears_in'])-3})"
            md.append(f"| `{r['tag']}` | {r['count']} | {paths} |")
        if len(report.rare_tags) > 30:
            md.append("")
            md.append(f"_(另有 {len(report.rare_tags)-30} 個未列出)_")
    md.append("")

    # 5. Promotion candidates
    md.append("## 5. Promotion 候選(10_Research/ 中可搬進 20_Knowledge/ 的卡)")
    md.append("")
    if not report.promotion_candidates:
        md.append("✓ 無待 promote 的 Research 卡")
    else:
        md.append("| ID | 名稱 | Research path | Target |")
        md.append("|---|---|---|---|")
        for p in report.promotion_candidates:
            md.append(f"| `{p['id']}` | {p['name']} | `{p['research_path']}` | `{p['target_path']}` |")
        md.append("")
        md.append(f"_共 {len(report.promotion_candidates)} 張可 promote(M5 subagent 將自動處理)_")
    md.append("")

    # 6. Schema drift
    md.append(f"## 6. Schema 版本漂移(card schema_version != {CURRENT_SCHEMA_VERSION})")
    md.append("")
    if not report.schema_drift:
        md.append(f"✓ 所有卡 schema_version = `{CURRENT_SCHEMA_VERSION}`")
    else:
        md.append("| ID | card version | path |")
        md.append("|---|---|---|")
        for d in report.schema_drift:
            md.append(f"| `{d['id']}` | `{d['card_schema_version']}` | `{d['path']}` |")
        md.append("")
        md.append("_應跑 migration 升級這些卡(M1.5 framework)_")
    md.append("")

    md.append("---")
    md.append("")
    md.append("> 本報告自動產出於 [`weekly-audit.sh`](../weekly-audit.sh) → [`audit.py`](../audit.py)")
    md.append("> 對照 BLUEPRINT.md §2.2.2 的 audit 規格")

    return "\n".join(md) + "\n"

# =============================================================================
# CLI
# =============================================================================

def main() -> int:
    parser = argparse.ArgumentParser(description="Knowledge System weekly audit")
    parser.add_argument("--stdout", action="store_true", help="also print report to stdout")
    parser.add_argument("--json", action="store_true", help="output JSON instead of markdown")
    parser.add_argument("--output", help="custom output path")
    args = parser.parse_args()

    report = run_audit()

    if args.json:
        # Convert to JSON-friendly dict
        data = {
            "timestamp": report.timestamp,
            "kb_root": report.kb_root,
            "files_total": report.files_total,
            "schema_version": CURRENT_SCHEMA_VERSION,
            "orphans": report.orphans,
            "duplicates": report.duplicates,
            "stale": report.stale,
            "rare_tags": report.rare_tags,
            "promotion_candidates": report.promotion_candidates,
            "schema_drift": report.schema_drift,
        }
        out_text = json.dumps(data, ensure_ascii=False, indent=2)
        ext = "json"
    else:
        out_text = render_markdown(report)
        ext = "md"

    today = datetime.now().strftime("%Y-%m-%d")
    if args.output:
        out_path = Path(args.output)
    else:
        out_dir = SCRIPT_DIR / "audit-reports"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{today}.{ext}"

    out_path.write_text(out_text, encoding="utf-8")
    print(f"Audit report written to: {out_path}")
    print(f"  files_total = {report.files_total}")
    print(f"  orphans     = {len(report.orphans)}")
    print(f"  duplicates  = {len(report.duplicates)}")
    print(f"  stale       = {len(report.stale)}")
    print(f"  rare_tags   = {len(report.rare_tags)}")
    print(f"  promotions  = {len(report.promotion_candidates)}")
    print(f"  schema_drift= {len(report.schema_drift)}")

    if args.stdout:
        print()
        print("─" * 60)
        print(out_text)

    return 0

if __name__ == "__main__":
    sys.exit(main())
