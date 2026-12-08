"""Content pipeline: validate seed JSON and build the read-only content.sqlite.

Standard library only. The output is deterministic: rows are inserted in a fixed
order and no timestamps are written, so `sqlite3 content.sqlite .dump` is stable
for identical inputs (CI relies on this).
"""
from __future__ import annotations

import json
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

TRACKS = ("igListening", "speech", "smallTalk", "meeting", "paper", "email")
DEFAULT_REGISTER = {
    "igListening": "casual",
    "smallTalk": "casual",
    "speech": "professional",
    "meeting": "professional",
    "paper": "professional",
    "email": "professional",
}
REGISTERS = ("casual", "professional")
FUNCTIONS = (
    "opening", "responding", "extending", "transition", "emphasis", "buffer", "request",
    "closing", "hedging", "contrast", "gap", "reporting", "reaction", "connectedSpeech",
    "summarizing", "followUp", "thanks", "scheduling",
)
ID_PREFIX = {
    "igListening": "ig", "speech": "sp", "smallTalk": "st",
    "meeting": "mt", "paper": "pa", "email": "em",
}
REQUIRED_PHRASE_FIELDS = ("id", "text", "function", "meaningZh", "usageZh", "situation", "dialogue")
DIALOGUE_LINE = re.compile(r"^([A-Za-z]{1,12}):\s*(.+)$")

SCHEMA = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE phrases (
    id TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    track TEXT NOT NULL,
    function TEXT NOT NULL,
    register TEXT NOT NULL,
    meaning_zh TEXT NOT NULL,
    usage_zh TEXT NOT NULL,
    situation TEXT NOT NULL,
    example TEXT,
    cue TEXT,
    key_chunk TEXT,
    dialogue_json TEXT NOT NULL,
    sort_order INTEGER NOT NULL
);
CREATE TABLE frameworks (
    id TEXT PRIMARY KEY,
    track TEXT NOT NULL,
    name TEXT NOT NULL,
    summary_zh TEXT NOT NULL,
    steps_json TEXT NOT NULL,
    sort_order INTEGER NOT NULL
);
CREATE TABLE upgrades (
    id TEXT PRIMARY KEY,
    track TEXT NOT NULL,
    plain TEXT NOT NULL,
    better TEXT NOT NULL,
    distractors_json TEXT NOT NULL,
    note_zh TEXT NOT NULL,
    sort_order INTEGER NOT NULL
);
CREATE TABLE dictionary (
    word TEXT NOT NULL,
    pos TEXT NOT NULL,
    ipa_us TEXT,
    ipa_uk TEXT,
    senses_json TEXT NOT NULL,
    synonyms_json TEXT NOT NULL,
    PRIMARY KEY (word, pos)
);
"""
SCHEMA_VERSION = "1"


class ContentError(ValueError):
    """Raised with a message naming the offending file and record."""


@dataclass
class Content:
    phrases: list[dict] = field(default_factory=list)
    frameworks: list[dict] = field(default_factory=list)
    upgrades: list[dict] = field(default_factory=list)
    dictionary: list[dict] = field(default_factory=list)


def _dump(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ContentError(f"{path}: invalid JSON ({exc})") from exc


def parse_dialogue(lines: list[str], where: str) -> list[dict]:
    if not isinstance(lines, list) or len(lines) < 2:
        raise ContentError(f"{where}: dialogue needs at least two lines")
    parsed = []
    for line in lines:
        match = DIALOGUE_LINE.match(line.strip()) if isinstance(line, str) else None
        if not match:
            raise ContentError(f"{where}: dialogue line must look like 'A: text', got {line!r}")
        parsed.append({"speaker": match.group(1), "line": match.group(2).strip()})
    return parsed


def validate_phrase(raw: dict, track: str, where: str) -> dict:
    for key in REQUIRED_PHRASE_FIELDS:
        if not raw.get(key):
            raise ContentError(f"{where}: missing '{key}'")
    pid = raw["id"]
    prefix = ID_PREFIX[track] + "-"
    if not pid.startswith(prefix):
        raise ContentError(f"{where}: id must start with '{prefix}'")
    if raw["function"] not in FUNCTIONS:
        raise ContentError(f"{where}: unknown function '{raw['function']}'")
    register = raw.get("register", DEFAULT_REGISTER[track])
    if register not in REGISTERS:
        raise ContentError(f"{where}: unknown register '{register}'")
    key_chunk = raw.get("keyChunk")
    if key_chunk and key_chunk not in raw["text"]:
        raise ContentError(f"{where}: keyChunk '{key_chunk}' is not a substring of text")
    unknown = set(raw) - {*REQUIRED_PHRASE_FIELDS, "register", "example", "cue", "keyChunk"}
    if unknown:
        raise ContentError(f"{where}: unknown fields {sorted(unknown)}")
    return {
        "id": pid,
        "text": raw["text"].strip(),
        "track": track,
        "function": raw["function"],
        "register": register,
        "meaningZh": raw["meaningZh"].strip(),
        "usageZh": raw["usageZh"].strip(),
        "situation": raw["situation"].strip(),
        "example": (raw.get("example") or "").strip() or None,
        "cue": (raw.get("cue") or "").strip() or None,
        "keyChunk": key_chunk or None,
        "dialogue": parse_dialogue(raw["dialogue"], where),
    }


def validate_framework(raw: dict, where: str) -> dict:
    for key in ("id", "track", "name", "summaryZh", "steps"):
        if not raw.get(key):
            raise ContentError(f"{where}: missing '{key}'")
    if raw["track"] not in TRACKS:
        raise ContentError(f"{where}: unknown track '{raw['track']}'")
    steps = []
    for i, step in enumerate(raw["steps"]):
        if not step.get("title") or not step.get("detailZh"):
            raise ContentError(f"{where}: step {i} needs 'title' and 'detailZh'")
        steps.append({"title": step["title"], "detailZh": step["detailZh"]})
    return {**{k: raw[k] for k in ("id", "track", "name", "summaryZh")}, "steps": steps}


def validate_upgrade(raw: dict, where: str) -> dict:
    for key in ("id", "track", "plain", "better", "distractors"):
        if not raw.get(key):
            raise ContentError(f"{where}: missing '{key}'")
    if raw["track"] not in TRACKS:
        raise ContentError(f"{where}: unknown track '{raw['track']}'")
    distractors = [d for d in raw["distractors"] if d.strip().lower() != raw["better"].strip().lower()]
    if len({d.strip().lower() for d in distractors}) < 2:
        raise ContentError(f"{where}: needs at least two distinct distractors")
    return {
        "id": raw["id"], "track": raw["track"], "plain": raw["plain"], "better": raw["better"],
        "distractors": distractors, "noteZh": raw.get("noteZh", ""),
    }


def _check_unique(items: list[dict], kind: str) -> None:
    seen: set[str] = set()
    for item in items:
        if item["id"] in seen:
            raise ContentError(f"duplicate {kind} id '{item['id']}'")
        seen.add(item["id"])


def load_content(root: Path) -> Content:
    """Read and validate everything under `content/`."""
    content = Content()
    phrase_dir = root / "phrases"
    for track in TRACKS:
        path = phrase_dir / f"{track}.json"
        if not path.exists():
            continue
        for i, raw in enumerate(_load_json(path)):
            where = f"{path.name}[{i}] {raw.get('id', '?')}"
            content.phrases.append(validate_phrase(raw, track, where))
    _check_unique(content.phrases, "phrase")

    fw_path = root / "frameworks.json"
    if fw_path.exists():
        content.frameworks = [validate_framework(r, f"frameworks.json[{i}]") for i, r in enumerate(_load_json(fw_path))]
        _check_unique(content.frameworks, "framework")

    up_path = root / "upgrades.json"
    if up_path.exists():
        content.upgrades = [validate_upgrade(r, f"upgrades.json[{i}]") for i, r in enumerate(_load_json(up_path))]
        _check_unique(content.upgrades, "upgrade")

    dict_path = root / "dictionary.json"
    if dict_path.exists():
        content.dictionary = _load_json(dict_path)
    return content


def build_sqlite(content: Content, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    if tmp.exists():
        tmp.unlink()
    conn = sqlite3.connect(tmp)
    try:
        conn.executescript(SCHEMA)
        counts = {
            "schema_version": SCHEMA_VERSION,
            "phrase_count": str(len(content.phrases)),
            "framework_count": str(len(content.frameworks)),
            "upgrade_count": str(len(content.upgrades)),
            "dictionary_count": str(len(content.dictionary)),
        }
        conn.executemany("INSERT INTO meta VALUES (?, ?)", sorted(counts.items()))
        conn.executemany(
            "INSERT INTO phrases VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [
                (p["id"], p["text"], p["track"], p["function"], p["register"], p["meaningZh"],
                 p["usageZh"], p["situation"], p["example"], p["cue"], p["keyChunk"],
                 _dump(p["dialogue"]), i)
                for i, p in enumerate(content.phrases)
            ],
        )
        conn.executemany(
            "INSERT INTO frameworks VALUES (?,?,?,?,?,?)",
            [(f["id"], f["track"], f["name"], f["summaryZh"], _dump(f["steps"]), i)
             for i, f in enumerate(content.frameworks)],
        )
        conn.executemany(
            "INSERT INTO upgrades VALUES (?,?,?,?,?,?,?)",
            [(u["id"], u["track"], u["plain"], u["better"], _dump(u["distractors"]), u["noteZh"], i)
             for i, u in enumerate(content.upgrades)],
        )
        conn.executemany(
            "INSERT INTO dictionary VALUES (?,?,?,?,?,?)",
            [(d["word"], d["pos"], d.get("ipaUS"), d.get("ipaUK"), _dump(d["senses"]), _dump(d.get("synonyms", [])))
             for d in sorted(content.dictionary, key=lambda d: (d["word"], d["pos"]))],
        )
        conn.commit()
    finally:
        conn.close()
    tmp.replace(out)


def dump_sql(path: Path) -> str:
    conn = sqlite3.connect(path)
    try:
        return "\n".join(conn.iterdump())
    finally:
        conn.close()


WORD = re.compile(r"[A-Za-z][A-Za-z'\-]*")


def vocabulary(content: Content) -> list[str]:
    """Lowercased words and full phrases appearing in seed phrases (the dictionary filter list)."""
    words: set[str] = set()
    for p in content.phrases:
        words.update(w.lower().strip("'-") for w in WORD.findall(p["text"]))
        if p["keyChunk"]:
            words.add(p["keyChunk"].lower())
    for u in content.upgrades:
        words.update(w.lower().strip("'-") for w in WORD.findall(u["better"]))
    return sorted(w for w in words if w)
