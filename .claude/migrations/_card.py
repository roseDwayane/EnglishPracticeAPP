"""
Card — frontmatter + body wrapper used by migrations.

Each migration receives a Card instance, mutates its frontmatter (a dict) or
body (a string), and returns the same Card. The runner serializes back to disk
preserving canonical key order.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:
    raise SystemExit("ERROR: PyYAML not installed. Run: pip install --break-system-packages pyyaml")

# Canonical key order — matches 20_Knowledge/_META.md §2.1 + promote.py
_KEY_ORDER = [
    "schema_version", "id", "type", "name", "description",
    "asjc", "asjc_label", "cpc", "cpc_label", "tags",
    "domain", "field",
    "status", "created", "updated",
    "parent", "parts", "depends_on", "caused_by", "causes",
    "related_lines", "related_planes", "related_body",
    # Type-specific tail
    "source", "year", "claim_type",                    # Point
    "relation_type", "endpoints", "debate_status",     # Line
    "member_points", "adjacent_planes",                # Plane
    "body_role", "modules", "feedback_loops",          # Body
    "moc_kind", "audience", "generated_by", "original_query",  # MOC
]


@dataclass
class Card:
    path: Path
    frontmatter: dict
    body: str
    raw_text: str = ""  # original raw file content (for diff display)

    # ────────── Constructors ──────────

    @classmethod
    def from_file(cls, path: Path) -> "Card":
        text = path.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n?", text, re.DOTALL)
        if not m:
            raise ValueError(f"{path}: no frontmatter")
        try:
            fm = yaml.safe_load(m.group(1))
        except yaml.YAMLError as e:
            raise ValueError(f"{path}: YAML parse error: {e}")
        if not isinstance(fm, dict):
            raise ValueError(f"{path}: frontmatter is not a YAML mapping")
        body = text[m.end():]
        return cls(path=path, frontmatter=fm, body=body, raw_text=text)

    # ────────── Schema version helpers ──────────

    def schema_version(self) -> str | None:
        v = self.frontmatter.get("schema_version")
        return None if v is None else str(v)

    def set_schema_version(self, version: str) -> None:
        self.frontmatter["schema_version"] = str(version)

    # ────────── Serialization ──────────

    def serialize(self) -> str:
        """Render the card back to markdown text, preserving canonical key order."""
        return _serialize_yaml(self.frontmatter) + "\n" + self.body

    def save(self) -> None:
        self.path.write_text(self.serialize(), encoding="utf-8")

    # ────────── Diff helper ──────────

    def diff_summary(self) -> str:
        new_text = self.serialize()
        if new_text == self.raw_text:
            return "(no change)"
        # Simple key-level diff of frontmatter
        old_match = re.match(r"^---\n(.*?)\n---", self.raw_text, re.DOTALL)
        old_fm = yaml.safe_load(old_match.group(1)) if old_match else {}
        if not isinstance(old_fm, dict):
            old_fm = {}
        old_keys = set(old_fm.keys())
        new_keys = set(self.frontmatter.keys())
        added = new_keys - old_keys
        removed = old_keys - new_keys
        changed = {k for k in old_keys & new_keys if old_fm[k] != self.frontmatter[k]}
        parts = []
        if added: parts.append(f"+{sorted(added)}")
        if removed: parts.append(f"-{sorted(removed)}")
        if changed: parts.append(f"~{sorted(changed)}")
        return ", ".join(parts) if parts else "(body change only)"


# ────────── YAML serialization (custom, preserves order + quoting) ──────────

def _serialize_yaml(fm: dict) -> str:
    lines = ["---"]
    seen = set()
    for k in _KEY_ORDER:
        if k in fm:
            lines.append(_format_field(k, fm[k]))
            seen.add(k)
    for k, v in fm.items():
        if k not in seen:
            lines.append(_format_field(k, v))
    lines.append("---")
    return "\n".join(lines)


def _format_field(k: str, v) -> str:
    import datetime as _dt
    if v is None:
        return f"{k}:"
    if isinstance(v, _dt.date):  # also catches datetime
        return f"{k}: {v.isoformat()}"
    if isinstance(v, list):
        if not v:
            return f"{k}: []"
        if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
            return f"{k}: [{', '.join(repr(x) for x in v)}]"
        formatted = [_yaml_quote(str(x)) for x in v]
        return f"{k}: [{', '.join(formatted)}]"
    if isinstance(v, str):
        return f"{k}: {_yaml_quote(v)}"
    if isinstance(v, bool):
        return f"{k}: {str(v).lower()}"
    if isinstance(v, (int, float)):
        return f"{k}: {v}"
    return f"{k}: {v!r}"


def _yaml_quote(s: str) -> str:
    if not s:
        return '""'
    if any(c in s for c in [':', '#', '"', "'", '\n', '@', '&', '*', '!', '|', '>', '?', '%', '`', '[', ']', '{', '}']) or s.strip() != s:
        return '"' + s.replace('"', '\\"') + '"'
    if s.lower() in {"yes", "no", "true", "false", "null", "~"}:
        return f'"{s}"'
    # Quote numeric-looking strings (e.g. "1.0" must stay a string, not become float)
    try:
        float(s)
        return f'"{s}"'
    except ValueError:
        pass
    return s


# ────────── Version comparison ──────────

def parse_version(v: str | None) -> tuple[int, int]:
    """Parse 'X.Y' into (X, Y) tuple. Missing → (0, 0)."""
    if v is None or not v:
        return (0, 0)
    m = re.match(r"^(\d+)\.(\d+)$", str(v))
    if not m:
        return (0, 0)
    return (int(m.group(1)), int(m.group(2)))


def version_lt(a: str | None, b: str | None) -> bool:
    return parse_version(a) < parse_version(b)


def version_eq(a: str | None, b: str | None) -> bool:
    return parse_version(a) == parse_version(b)
