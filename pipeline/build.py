#!/usr/bin/env python3
"""Content pipeline CLI.

    python3 pipeline/build.py content                # seeds → App/Resources/content.sqlite
    python3 pipeline/build.py check                  # rebuild to a temp file, compare with the committed one
    python3 pipeline/build.py dictionary DUMP.jsonl  # filter a kaikki dump → content/dictionary.json + coverage report
    python3 pipeline/build.py stats                  # phrase counts per track and question-material coverage
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contentlib  # noqa: E402
import dictionary  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
OUTPUT = ROOT / "App" / "Resources" / "content.sqlite"


def cmd_content(_: argparse.Namespace) -> int:
    content = contentlib.load_content(CONTENT)
    contentlib.build_sqlite(content, OUTPUT)
    print(f"wrote {OUTPUT.relative_to(ROOT)}: {len(content.phrases)} phrases, "
          f"{len(content.frameworks)} frameworks, {len(content.upgrades)} upgrades, "
          f"{len(content.dictionary)} dictionary entries")
    return 0


def cmd_check(_: argparse.Namespace) -> int:
    content = contentlib.load_content(CONTENT)
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / "content.sqlite"
        contentlib.build_sqlite(content, fresh)
        if not OUTPUT.exists() or contentlib.dump_sql(fresh) != contentlib.dump_sql(OUTPUT):
            print("content.sqlite is out of date: run `python3 pipeline/build.py content` and commit it.")
            return 1
    print("content.sqlite matches the seeds.")
    return 0


def cmd_dictionary(args: argparse.Namespace) -> int:
    content = contentlib.load_content(CONTENT)
    wanted = contentlib.vocabulary(content)
    entries = dictionary.filter_entries(dictionary.read_jsonl(Path(args.dump)), set(wanted))
    report = dictionary.coverage(entries, wanted)
    if not args.dry_run:
        (CONTENT / "dictionary.json").write_text(
            json.dumps(entries, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    missing = report.pop("missing")
    print(json.dumps(report, indent=2))
    print(f"missing ({len(missing)}): {', '.join(missing[:40])}{' …' if len(missing) > 40 else ''}")
    return 0


def cmd_stats(_: argparse.Namespace) -> int:
    content = contentlib.load_content(CONTENT)
    per_track = Counter(p["track"] for p in content.phrases)
    print(f"{'track':<12} {'phrases':>7} {'cue':>5} {'chunk':>5}")
    for track in contentlib.TRACKS:
        ps = [p for p in content.phrases if p["track"] == track]
        print(f"{track:<12} {per_track[track]:>7} {sum(1 for p in ps if p['cue']):>5} "
              f"{sum(1 for p in ps if p['keyChunk']):>5}")
    print(f"total phrases: {len(content.phrases)}; frameworks: {len(content.frameworks)}; "
          f"upgrades: {len(content.upgrades)}; dictionary: {len(content.dictionary)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("content").set_defaults(func=cmd_content)
    sub.add_parser("check").set_defaults(func=cmd_check)
    sub.add_parser("stats").set_defaults(func=cmd_stats)
    d = sub.add_parser("dictionary")
    d.add_argument("dump", help="kaikki.org English JSONL (streamed; may be several GB)")
    d.add_argument("--dry-run", action="store_true", help="print coverage without writing content/dictionary.json")
    d.set_defaults(func=cmd_dictionary)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except contentlib.ContentError as exc:
        print(f"content error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
