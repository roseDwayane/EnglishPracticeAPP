#!/usr/bin/env python3
"""
Knowledge System validator (on-save hook core).

Implements BLUEPRINT.md §2.2.1 — 6 checks:
  1. Frontmatter required fields complete (per _META.md §2.1)
  2. type ↔ folder consistency
  3. Wiki-links resolve (or are tagged as external)
  4. ASJC codes are 4-digit integers in valid range
  5. CPC codes match ^[A-H]\\d{2}[A-Z]\\d+(/\\d+)?$
  6. ID matches filename stem

Usage
-----
  python3 validate.py <path>          # validate a single file
  python3 validate.py --all           # validate all KB files
  python3 validate.py --json          # output JSON for hook integration
  python3 validate.py <path> --json   # combine

Exit code:
  0 = all valid
  1 = errors found
  2 = invocation error (no path / file not found / not a markdown file)
"""

from __future__ import annotations
import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    sys.stderr.write("ERROR: PyYAML not installed. Run: pip install --break-system-packages pyyaml\n")
    sys.exit(2)

# =============================================================================
# Configuration — kept in sync with 20_Knowledge/_META.md §2.1
# =============================================================================

# Locate KB root: walk up from this script's location until we find 20_Knowledge/
SCRIPT_DIR = Path(__file__).resolve().parent
KB_ROOT = None
for parent in [SCRIPT_DIR, *SCRIPT_DIR.parents]:
    if (parent / "Knowledge" / "_META.md").exists():
        KB_ROOT = parent
        break
if KB_ROOT is None:
    sys.stderr.write(f"ERROR: cannot locate KB root from {SCRIPT_DIR}\n")
    sys.exit(2)

KNOWLEDGE_DIR = KB_ROOT / "Knowledge"
RESEARCH_DIR = KB_ROOT / "Research"

# Required frontmatter fields (canonical schema, _META.md §2.1)
REQUIRED_FIELDS_BASE = [
    "schema_version", "id", "type", "name", "description",
    "asjc", "tags", "domain", "field",
    "status", "created", "updated",
    "parent", "parts", "depends_on", "caused_by", "causes",
    "related_lines", "related_planes", "related_body",
]

REQUIRED_FIELDS_BY_TYPE = {
    "point": REQUIRED_FIELDS_BASE + ["source", "year", "claim_type"],
    "line": REQUIRED_FIELDS_BASE + ["relation_type", "endpoints"],
    "plane": REQUIRED_FIELDS_BASE + ["member_points", "adjacent_planes"],
    "body": REQUIRED_FIELDS_BASE + ["body_role", "modules"],
    "moc": ["schema_version", "id", "type", "name", "description", "moc_kind",
            "tags", "domain", "status", "created", "updated"],
    "meta": ["schema_version", "name", "description", "type", "status",
             "created", "updated"],
    "template": ["schema_version", "id", "type", "name", "description"],
}

# type → expected folder (relative to 20_Knowledge/)
TYPE_FOLDER_MAP = {
    "point":    "10-Points",
    "line":     "20-Lines",
    "plane":    "30-Planes",
    "body":     "40-Body",
    "moc":      "_MOC",            # 也接受 _MOC/_adhoc
    "template": "00-Templates",
    "meta":     "",                # _META / BLUEPRINT / CHANGELOG / _LAB lives at root
}

VALID_TYPES = set(TYPE_FOLDER_MAP.keys())
VALID_STATUS = {"draft", "wip", "stable", "deprecated", "ephemeral", "experimental"}
VALID_CLAIM_TYPE = {"theoretical", "empirical", "methodological", "conceptual"}
VALID_RELATION_TYPE = {"debate", "evolution", "analogy", "causal", "hierarchy", "dependency"}
VALID_BODY_ROLE = {"descriptive", "prescriptive"}

# Current schema version (must match _META.md frontmatter)
CURRENT_SCHEMA_VERSION = "1.0"

# CPC regex (per _META reference/cpc_common.md)
CPC_RE = re.compile(r"^[A-H]\d{2}[A-Z]\d+(/\d+)?$")

# Wiki-link regex (Obsidian-style [[Target]] or [[Target|alias]] or [[Target#anchor]])
WIKI_LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")

# =============================================================================
# Data classes
# =============================================================================

@dataclass
class Issue:
    severity: str   # "error" | "warning"
    code: str       # short code, e.g. "E001"
    message: str

@dataclass
class CardReport:
    path: str
    type: str | None = None
    id: str | None = None
    issues: list[Issue] = field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "warning"]

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0

# =============================================================================
# Helpers
# =============================================================================

def parse_frontmatter(text: str) -> tuple[dict | None, str | None]:
    """Return (frontmatter dict, error message). One of them is None."""
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.DOTALL)
    if not m:
        return None, "no frontmatter (must start with --- ... ---)"
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        return None, f"YAML parse error: {e}"
    if not isinstance(fm, dict):
        return None, "frontmatter is not a YAML mapping"
    return fm, None

def get_all_card_paths(include_templates: bool = False) -> list[Path]:
    """Return all .md cards under 20_Knowledge/ that should be validated.

    Templates in 00-Templates/ contain placeholders like {NN} and are skipped
    by default (toggle with --include-templates).

    Modality subfolders (LVM/LSM/LEM) are skipped — they contain neutralized
    redirect stubs after the canonical rename (see CHANGELOG v1.6).
    """
    paths = []
    subs = ["10-Points", "20-Lines", "30-Planes", "40-Body", "_MOC"]
    if include_templates:
        subs.append("00-Templates")
    EXCLUDE_DIR_PARTS = {"LVM", "LSM", "LEM"}
    for sub in subs:
        d = KNOWLEDGE_DIR / sub
        if d.exists():
            for p in d.rglob("*.md"):
                if p.name.startswith("_README"):
                    continue
                if any(part in EXCLUDE_DIR_PARTS for part in p.parts):
                    continue
                paths.append(p)
    # Top-level meta files
    for meta in ["_META.md", "BLUEPRINT.md", "CHANGELOG.md", "_LAB.md"]:
        p = KNOWLEDGE_DIR / meta
        if p.exists():
            paths.append(p)
    return sorted(set(paths))

_H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)

def _extract_h1_aliases(text: str) -> list[str]:
    """Pull aliasable substrings from the first H1 heading.

    For "# Plane 1:預訓練監督訊號模組", returns:
      ["Plane 1:預訓練監督訊號模組",   (full)
       "Plane 1",                        (left of colon)
       "預訓練監督訊號模組",             (right of colon)
       "Plane 1: 預訓練監督訊號模組"]   (with space variant)
    """
    body = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.DOTALL)
    m = _H1_RE.search(body)
    if not m:
        return []
    full = m.group(1).strip()
    aliases = [full]
    # Split by colon (both ASCII : and Chinese :)
    for sep in [":", ":"]:
        if sep in full:
            left, right = full.split(sep, 1)
            aliases.extend([left.strip(), right.strip()])
            break
    # Drop parenthetical suffixes for further variants
    paren_stripped = re.sub(r"\s*[((].*?[))]\s*", " ", full).strip()
    if paren_stripped and paren_stripped != full:
        aliases.append(paren_stripped)
    return [a for a in aliases if a]


def _path_aliases(p: "Path") -> list[str]:
    """Return path-style aliases for a card.

    For 20_Knowledge/30-Planes/LVM/Plane-1-Pretraining-Signal.md returns:
      Plane-1-Pretraining-Signal
      LVM/Plane-1-Pretraining-Signal
      30-Planes/Plane-1-Pretraining-Signal
      30-Planes/LVM/Plane-1-Pretraining-Signal
      ../30-Planes/Plane-1-Pretraining-Signal
      ../30-Planes/LVM/Plane-1-Pretraining-Signal
    """
    try:
        rel = p.relative_to(KB_ROOT / "Knowledge")
    except ValueError:
        return [p.stem]
    parts = rel.parts
    stem = p.stem
    out = {stem}
    if len(parts) >= 2:
        layer = parts[0]
        out.add(f"{layer}/{stem}")
        out.add(f"../{layer}/{stem}")
        if len(parts) >= 3:
            sub = parts[1]
            out.add(f"{sub}/{stem}")
            out.add(f"{layer}/{sub}/{stem}")
            out.add(f"../{layer}/{sub}/{stem}")
    return list(out)


def get_internal_ids() -> set[str]:
    """All known card IDs (used for wiki-link resolution).

    Includes: frontmatter.id, filename stem, path-style aliases,
    H1 title + parts, explicit aliases field.
    """
    ids = set()
    for p in get_all_card_paths():
        try:
            text = p.read_text(encoding="utf-8")
            fm, _ = parse_frontmatter(text)
            if fm and isinstance(fm, dict):
                if "id" in fm:
                    ids.add(str(fm["id"]))
                if "aliases" in fm and isinstance(fm["aliases"], list):
                    for alias in fm["aliases"]:
                        if alias:
                            ids.add(str(alias))
            ids.update(_extract_h1_aliases(text))
        except Exception:
            pass
        ids.update(_path_aliases(p))
    return ids

# =============================================================================
# Validators
# =============================================================================

def check_frontmatter_fields(fm: dict, report: CardReport) -> None:
    """Check required fields are present for the card's type."""
    typ = fm.get("type")
    if typ is None:
        report.issues.append(Issue("error", "E001", "missing required field: type"))
        return
    if typ not in VALID_TYPES:
        report.issues.append(Issue("error", "E002", f"invalid type: {typ!r} (allowed: {sorted(VALID_TYPES)})"))
        return
    report.type = typ
    required = REQUIRED_FIELDS_BY_TYPE.get(typ, REQUIRED_FIELDS_BASE)
    missing = [f for f in required if f not in fm]
    for fname in missing:
        report.issues.append(Issue("error", "E010", f"missing required field for type={typ}: {fname}"))

def check_schema_version(fm: dict, report: CardReport) -> None:
    sv = fm.get("schema_version")
    if sv is None:
        return  # already reported by required-field check
    if not isinstance(sv, str):
        report.issues.append(Issue("error", "E020", f"schema_version must be a string, got {type(sv).__name__}: {sv!r}"))
        return
    if sv != CURRENT_SCHEMA_VERSION:
        report.issues.append(Issue("warning", "W021",
            f"schema_version {sv!r} differs from current {CURRENT_SCHEMA_VERSION!r} — consider running migration"))

def check_status(fm: dict, report: CardReport) -> None:
    s = fm.get("status")
    if s is not None and s not in VALID_STATUS:
        report.issues.append(Issue("error", "E030", f"invalid status: {s!r} (allowed: {sorted(VALID_STATUS)})"))

def check_claim_type(fm: dict, report: CardReport) -> None:
    if report.type != "point":
        return
    ct = fm.get("claim_type")
    if ct is not None and ct not in VALID_CLAIM_TYPE:
        report.issues.append(Issue("error", "E031", f"invalid claim_type: {ct!r} (allowed: {sorted(VALID_CLAIM_TYPE)})"))

def check_relation_type(fm: dict, report: CardReport) -> None:
    if report.type != "line":
        return
    rt = fm.get("relation_type")
    if rt is not None and rt not in VALID_RELATION_TYPE:
        report.issues.append(Issue("error", "E032", f"invalid relation_type: {rt!r} (allowed: {sorted(VALID_RELATION_TYPE)})"))

def check_body_role(fm: dict, report: CardReport) -> None:
    if report.type != "body":
        return
    br = fm.get("body_role")
    if br is not None and br not in VALID_BODY_ROLE:
        report.issues.append(Issue("error", "E033", f"invalid body_role: {br!r} (allowed: {sorted(VALID_BODY_ROLE)})"))

def check_type_folder_consistency(fm: dict, path: Path, report: CardReport) -> None:
    """type=point must live under 20_Knowledge/10-Points/, etc."""
    typ = fm.get("type")
    if typ not in TYPE_FOLDER_MAP:
        return  # already reported
    expected_folder = TYPE_FOLDER_MAP[typ]
    if not expected_folder:
        return  # meta files have no folder constraint
    try:
        rel = path.relative_to(KB_ROOT) if path.is_absolute() else path
    except ValueError:
        # File outside KB_ROOT (e.g. test card or detached file)
        report.issues.append(Issue("warning", "W040",
            f"file is outside KB root ({KB_ROOT}) — type-folder check skipped"))
        return
    parts = rel.parts
    # Expect 20_Knowledge/<expected_folder>/...
    if len(parts) < 2 or parts[0] != "Knowledge":
        report.issues.append(Issue("warning", "W040",
            f"file is not under 20_Knowledge/ — type-folder check skipped"))
        return
    if parts[1] != expected_folder and not (parts[1] == "_MOC" and expected_folder == "_MOC"):
        report.issues.append(Issue("error", "E041",
            f"type={typ!r} should be under 20_Knowledge/{expected_folder}/, found 20_Knowledge/{parts[1]}/"))

def check_id_filename_match(fm: dict, path: Path, report: CardReport) -> None:
    cid = fm.get("id")
    if cid is None:
        return  # already reported
    report.id = str(cid)
    if path.stem != str(cid):
        report.issues.append(Issue("error", "E050",
            f"id {cid!r} does not match filename stem {path.stem!r}"))

def check_asjc_codes(fm: dict, report: CardReport) -> None:
    asjc = fm.get("asjc", [])
    if not isinstance(asjc, list):
        report.issues.append(Issue("error", "E060", f"asjc must be a list, got {type(asjc).__name__}"))
        return
    for code in asjc:
        if not isinstance(code, int):
            report.issues.append(Issue("error", "E061",
                f"asjc code must be integer, got {code!r} ({type(code).__name__})"))
            continue
        if not (1000 <= code <= 9999):
            report.issues.append(Issue("error", "E062",
                f"asjc code {code} out of valid 4-digit range [1000, 9999]"))

def check_cpc_codes(fm: dict, report: CardReport) -> None:
    cpc = fm.get("cpc", [])
    if cpc is None:
        return
    if not isinstance(cpc, list):
        report.issues.append(Issue("error", "E070", f"cpc must be a list, got {type(cpc).__name__}"))
        return
    for code in cpc:
        if not isinstance(code, str):
            report.issues.append(Issue("error", "E071",
                f"cpc code must be string, got {code!r} ({type(code).__name__})"))
            continue
        if not CPC_RE.match(code):
            report.issues.append(Issue("error", "E072",
                f"cpc code {code!r} does not match format ^[A-H]\\d{{2}}[A-Z]\\d+(/\\d+)?$"))

def _normalize_ref(s: str) -> str:
    """Lowercase + collapse all whitespace/hyphens/underscores to single underscore."""
    return re.sub(r"[-_\s]+", "_", s.lower()).strip("_")


def check_wiki_links(text: str, internal_ids: set[str], report: CardReport) -> None:
    """Find all [[X]] in body, warn about those not resolving to internal IDs."""
    body = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.DOTALL)
    fm_match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    fm = yaml.safe_load(fm_match.group(1)) if fm_match else {}
    fm_refs = []
    for fld in ["parent", "parts", "depends_on", "caused_by", "causes",
                "related_lines", "related_planes", "related_body",
                "endpoints", "member_points", "adjacent_planes", "modules"]:
        v = fm.get(fld)
        if isinstance(v, list):
            fm_refs.extend([str(x) for x in v if x])
        elif isinstance(v, str) and v:
            fm_refs.append(v)
    body_refs = WIKI_LINK_RE.findall(body)
    all_refs = set(body_refs) | set(fm_refs)

    # Build normalized lookup
    normalized_ids = {_normalize_ref(i) for i in internal_ids}

    for ref in sorted(all_refs):
        if ref in internal_ids:
            continue  # exact match
        if _normalize_ref(ref) in normalized_ids:
            continue  # normalize match (e.g., "SigLIP 2" → SigLIP-2)
        report.issues.append(Issue("warning", "W080",
            f"reference {ref!r} does not resolve to any internal card"))

# =============================================================================
# Main validate function
# =============================================================================

def validate_file(path: Path, internal_ids: set[str] | None = None) -> CardReport:
    report = CardReport(path=str(path))

    if not path.exists():
        report.issues.append(Issue("error", "E000", f"file does not exist: {path}"))
        return report
    if path.suffix != ".md":
        report.issues.append(Issue("error", "E000", f"not a markdown file: {path}"))
        return report

    text = path.read_text(encoding="utf-8")
    # Skip neutralized redirect files (HTML comment-only)
    if text.lstrip().startswith("<!--"):
        return report  # silent pass; these are intentional redirects
    fm, fm_err = parse_frontmatter(text)
    if fm is None:
        report.issues.append(Issue("error", "E001", fm_err or "no frontmatter"))
        return report

    # Resolve internal IDs lazily if not provided
    if internal_ids is None:
        internal_ids = get_internal_ids()

    check_frontmatter_fields(fm, report)
    check_schema_version(fm, report)
    check_status(fm, report)
    check_claim_type(fm, report)
    check_relation_type(fm, report)
    check_body_role(fm, report)
    check_type_folder_consistency(fm, path, report)
    check_id_filename_match(fm, path, report)
    check_asjc_codes(fm, report)
    check_cpc_codes(fm, report)
    check_wiki_links(text, internal_ids, report)

    return report

# =============================================================================
# CLI
# =============================================================================

def format_report_human(report: CardReport) -> str:
    rel = Path(report.path)
    try:
        rel = rel.relative_to(KB_ROOT)
    except ValueError:
        pass
    lines = []
    if report.is_valid and not report.warnings:
        return f"✓ {rel}"
    err_count = len(report.errors)
    warn_count = len(report.warnings)
    if err_count == 0:
        lines.append(f"⚠ {rel} ({warn_count} warning{'s' if warn_count != 1 else ''})")
    else:
        lines.append(f"✗ {rel} ({err_count} error{'s' if err_count != 1 else ''}, {warn_count} warning{'s' if warn_count != 1 else ''})")
    for issue in report.issues:
        sym = "ERROR" if issue.severity == "error" else "WARN "
        lines.append(f"    [{sym} {issue.code}] {issue.message}")
    return "\n".join(lines)

def main() -> int:
    parser = argparse.ArgumentParser(description="Knowledge System validator")
    parser.add_argument("path", nargs="?", help="path to .md file (omit to validate all)")
    parser.add_argument("--all", action="store_true", help="validate all KB cards")
    parser.add_argument("--json", action="store_true", help="output JSON")
    parser.add_argument("--quiet", action="store_true", help="only print errors/warnings (no ✓ lines)")
    parser.add_argument("--include-templates", action="store_true", help="also validate 00-Templates/ (which contain placeholders)")
    args = parser.parse_args()

    internal_ids = get_internal_ids()

    if args.all or args.path is None:
        targets = get_all_card_paths(include_templates=args.include_templates)
    else:
        targets = [Path(args.path).resolve()]

    reports = [validate_file(p, internal_ids) for p in targets]

    total_errors = sum(len(r.errors) for r in reports)
    total_warnings = sum(len(r.warnings) for r in reports)

    if args.json:
        out = {
            "schema_version": CURRENT_SCHEMA_VERSION,
            "kb_root": str(KB_ROOT),
            "files_checked": len(reports),
            "errors": total_errors,
            "warnings": total_warnings,
            "reports": [
                {
                    "path": r.path,
                    "type": r.type,
                    "id": r.id,
                    "is_valid": r.is_valid,
                    "issues": [asdict(i) for i in r.issues],
                }
                for r in reports
            ],
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        for r in reports:
            if args.quiet and r.is_valid and not r.warnings:
                continue
            print(format_report_human(r))
        print(f"\n— checked {len(reports)} files: {total_errors} error(s), {total_warnings} warning(s)")

    return 1 if total_errors > 0 else 0

if __name__ == "__main__":
    sys.exit(main())
