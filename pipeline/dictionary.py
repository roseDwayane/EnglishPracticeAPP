"""Filter a kaikki.org (wiktextract) English JSONL dump down to the words the app uses.

The full English dump is several GB, so it is streamed line by line and never
committed (`pipeline/data/` is gitignored). The filtered result is written to
`content/dictionary.json`, which is small and committed, so building the app's
content.sqlite stays reproducible without the dump.
"""
from __future__ import annotations

import json
from collections.abc import Iterable, Iterator
from pathlib import Path

# Sense tags that mark material we never want to teach.
DROP_TAGS = {
    "obsolete", "archaic", "dated", "historical", "rare", "nonstandard", "misspelling",
    "dialectal", "Scotland", "Ireland", "Australia", "New-Zealand", "South-Africa", "India",
    "vulgar", "derogatory", "offensive", "slur", "alt-of", "form-of",
}
MAX_SENSES = 4
MAX_SYNONYMS = 6
MAX_EXAMPLE_CHARS = 160


def _keep_sense(sense: dict) -> bool:
    tags = set(sense.get("tags", [])) | set(sense.get("raw_tags", []))
    return bool(sense.get("glosses")) and not (tags & DROP_TAGS)


def _example(sense: dict) -> str | None:
    for ex in sense.get("examples", []):
        text = (ex.get("text") or "").strip()
        # Dated quotations carry a reference ("1611, King James Bible…"); keep plain usage examples only.
        if text and not ex.get("ref") and len(text) <= MAX_EXAMPLE_CHARS:
            return text
    return None


def _ipa(sounds: list[dict], region: str) -> str | None:
    for s in sounds:
        tags = s.get("tags", []) + s.get("raw_tags", [])
        if s.get("ipa") and region in tags:
            return s["ipa"]
    # Fall back to an untagged pronunciation for the US slot.
    if region == "US":
        for s in sounds:
            if s.get("ipa") and not s.get("tags"):
                return s["ipa"]
    return None


def simplify(entry: dict) -> dict | None:
    """Turn one wiktextract entry into the app's DictionaryEntry shape, or None if nothing usable."""
    if entry.get("lang_code", "en") != "en":
        return None
    senses = []
    for sense in entry.get("senses", []):
        if not _keep_sense(sense):
            continue
        senses.append({
            "gloss": sense["glosses"][-1],
            "tags": sorted(t for t in sense.get("tags", []) if t not in DROP_TAGS),
            "example": _example(sense),
        })
        if len(senses) == MAX_SENSES:
            break
    if not senses:
        return None
    synonyms: list[str] = []
    for syn in entry.get("synonyms", []):
        word = syn.get("word")
        tags = set(syn.get("tags", []))
        if word and word not in synonyms and not (tags & DROP_TAGS):
            synonyms.append(word)
        if len(synonyms) == MAX_SYNONYMS:
            break
    sounds = entry.get("sounds", [])
    return {
        "word": entry["word"].lower(),
        "pos": entry.get("pos", ""),
        "ipaUS": _ipa(sounds, "US"),
        "ipaUK": _ipa(sounds, "UK"),
        "senses": senses,
        "synonyms": synonyms,
    }


def read_jsonl(path: Path) -> Iterator[dict]:
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield json.loads(line)


def filter_entries(entries: Iterable[dict], wanted: set[str]) -> list[dict]:
    """Keep the first usable entry per (word, pos) for words in `wanted`."""
    kept: dict[tuple[str, str], dict] = {}
    for entry in entries:
        word = (entry.get("word") or "").lower()
        if word not in wanted:
            continue
        simple = simplify(entry)
        if simple and (simple["word"], simple["pos"]) not in kept:
            kept[(simple["word"], simple["pos"])] = simple
    return sorted(kept.values(), key=lambda d: (d["word"], d["pos"]))


def coverage(entries: list[dict], wanted: list[str]) -> dict:
    """Field coverage over the wanted word list (PLAN §6.1: measure before trusting the data)."""
    by_word: dict[str, list[dict]] = {}
    for e in entries:
        by_word.setdefault(e["word"], []).append(e)
    total = len(wanted) or 1

    def share(pred) -> float:
        return round(sum(1 for w in wanted if any(pred(e) for e in by_word.get(w, []))) / total, 3)

    return {
        "wanted": len(wanted),
        "found": sum(1 for w in wanted if w in by_word),
        "gloss": share(lambda e: bool(e["senses"])),
        "ipa": share(lambda e: bool(e["ipaUS"] or e["ipaUK"])),
        "synonyms": share(lambda e: bool(e["synonyms"])),
        "example": share(lambda e: any(s["example"] for s in e["senses"])),
        "missing": sorted(w for w in wanted if w not in by_word),
    }
