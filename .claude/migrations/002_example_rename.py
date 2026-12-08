"""
Migration 002 — example rename.

(Replace this docstring with what the migration does and why.)
"""
from __future__ import annotations

from_version = "1.0"
to_version = "1.0"  # noop
description = "(template stub — not yet implemented)"


def applies_to(card) -> bool:
    """Return True if this card needs this migration."""
    from _card import parse_version
    return False  # NEUTRALIZED — this is a template stub, not a real migration


def forward(card) -> None:
    """Mutate card.frontmatter in place to to_version."""
    fm = card.frontmatter
    # TODO: implement the v{from_version} → v{to_version} transformation
    fm["schema_version"] = to_version


def inverse(card) -> None:
    """Mutate card.frontmatter in place back to from_version."""
    fm = card.frontmatter
    # TODO: implement the inverse transformation
    fm["schema_version"] = from_version
