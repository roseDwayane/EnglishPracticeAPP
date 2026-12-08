"""
Migration 001 — Initial schema baseline (v0.0 → v1.0).

Brings any pre-1.0 card up to v1.0:
  - Adds `schema_version: "1.0"` if missing
  - Adds canonical required fields with empty / None defaults
  - Does NOT modify content body

Inverse (v1.0 → v0.0):
  - Removes `schema_version` and the fields v1.0 introduced

This is a baseline migration; all cards in 20_Knowledge/ are already v1.0 because
they were authored under the canonical schema. The migration is here to:
  1. Demonstrate the framework end-to-end
  2. Catch any future card that's manually authored without `schema_version`
  3. Serve as a template for migrations 002+

Per BLUEPRINT.md §2.5.
"""
from __future__ import annotations

# ─────────── Migration metadata ───────────

from_version = "0.0"
to_version = "1.0"
description = "Add schema_version=1.0 + canonical required fields with defaults"


# ─────────── Predicate: which cards does this apply to? ───────────

def applies_to(card) -> bool:
    """Return True if card has schema_version < 1.0 (or missing)."""
    from _card import parse_version
    sv = card.schema_version()
    return parse_version(sv) < (1, 0)


# ─────────── Forward: v0.0 → v1.0 ───────────

def forward(card) -> None:
    """Mutate card frontmatter in-place to v1.0 schema."""
    fm = card.frontmatter

    # Set version
    fm["schema_version"] = "1.0"

    # Add canonical required fields with sensible defaults if missing
    defaults = {
        "asjc": [],
        "asjc_label": [],
        "tags": [],
        "domain": [],
        "field": [],
        "status": "draft",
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
    typ = fm.get("type")
    if typ == "point":
        defaults.update({"source": "", "year": 0, "claim_type": "methodological"})
    elif typ == "line":
        defaults.update({"relation_type": "causal", "endpoints": []})
    elif typ == "plane":
        defaults.update({"member_points": [], "adjacent_planes": []})
    elif typ == "body":
        defaults.update({"body_role": "descriptive", "modules": [], "feedback_loops": []})

    for k, default_v in defaults.items():
        if k not in fm:
            fm[k] = default_v


# ─────────── Inverse: v1.0 → v0.0 ───────────

def inverse(card) -> None:
    """Mutate card frontmatter in-place back to v0.0 schema."""
    fm = card.frontmatter

    # Remove the v1.0-specific fields. We don't try to recreate the historical
    # state perfectly (impossible without a snapshot) — just strip the v1.0
    # additions so the schema_version field is gone.
    v1_only_fields = [
        "schema_version",
        "asjc", "asjc_label", "cpc", "cpc_label",
        "parent", "parts", "depends_on", "caused_by", "causes",
        "related_lines", "related_planes", "related_body",
        # Type-specific tail (added by v1.0)
        "source", "year", "claim_type",
        "relation_type", "endpoints", "debate_status",
        "member_points", "adjacent_planes",
        "body_role", "modules", "feedback_loops",
        "moc_kind", "audience", "generated_by", "original_query",
    ]
    for k in v1_only_fields:
        fm.pop(k, None)
