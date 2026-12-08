import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import contentlib  # noqa: E402
import dictionary  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"
REPO_CONTENT = Path(__file__).resolve().parents[2] / "content"


def phrase(**overrides):
    base = {
        "id": "st-001", "text": "Mind if I join you?", "function": "opening",
        "meaningZh": "我可以加入嗎？", "usageZh": "想坐到別人那桌", "situation": "A colleague is eating alone.",
        "cue": "Hey!", "keyChunk": "join you", "dialogue": ["A: Mind if I join you?", "B: Not at all."],
    }
    base.update(overrides)
    return base


class PhraseValidationTests(unittest.TestCase):
    def test_valid_phrase_gets_default_register_and_parsed_dialogue(self):
        p = contentlib.validate_phrase(phrase(), "smallTalk", "t")
        self.assertEqual(p["register"], "casual")
        self.assertEqual(p["dialogue"][1], {"speaker": "B", "line": "Not at all."})

    def test_missing_field_names_the_record(self):
        with self.assertRaisesRegex(contentlib.ContentError, "x.json\\[3\\].*meaningZh"):
            contentlib.validate_phrase(phrase(meaningZh=""), "smallTalk", "x.json[3] st-001")

    def test_key_chunk_must_be_substring(self):
        with self.assertRaisesRegex(contentlib.ContentError, "keyChunk"):
            contentlib.validate_phrase(phrase(keyChunk="sit down"), "smallTalk", "t")

    def test_id_prefix_matches_track(self):
        with self.assertRaisesRegex(contentlib.ContentError, "mt-"):
            contentlib.validate_phrase(phrase(), "meeting", "t")

    def test_unknown_function_and_fields_rejected(self):
        with self.assertRaises(contentlib.ContentError):
            contentlib.validate_phrase(phrase(function="flirting"), "smallTalk", "t")
        with self.assertRaises(contentlib.ContentError):
            contentlib.validate_phrase(phrase(extra="x"), "smallTalk", "t")

    def test_bad_dialogue_line(self):
        with self.assertRaisesRegex(contentlib.ContentError, "dialogue"):
            contentlib.validate_phrase(phrase(dialogue=["no speaker here", "B: ok"]), "smallTalk", "t")

    def test_upgrade_needs_two_distinct_distractors(self):
        with self.assertRaises(contentlib.ContentError):
            contentlib.validate_upgrade({"id": "u", "track": "meeting", "plain": "a", "better": "b",
                                         "distractors": ["c", "C", "b"]}, "t")


class BuildTests(unittest.TestCase):
    def write_content(self, root: Path, phrases):
        (root / "phrases").mkdir(parents=True)
        (root / "phrases" / "smallTalk.json").write_text(json.dumps(phrases), encoding="utf-8")

    def test_duplicate_ids_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_content(root, [phrase(), phrase()])
            with self.assertRaisesRegex(contentlib.ContentError, "duplicate"):
                contentlib.load_content(root)

    def test_build_is_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_content(root, [phrase(), phrase(id="st-002", text="What got you into that?", keyChunk=None)])
            content = contentlib.load_content(root)
            a, b = root / "a.sqlite", root / "b.sqlite"
            contentlib.build_sqlite(content, a)
            contentlib.build_sqlite(content, b)
            self.assertEqual(contentlib.dump_sql(a), contentlib.dump_sql(b))
            self.assertIn("st-002", contentlib.dump_sql(a))

    def test_vocabulary_includes_words_and_chunks(self):
        content = contentlib.Content(phrases=[contentlib.validate_phrase(phrase(), "smallTalk", "t")])
        vocab = contentlib.vocabulary(content)
        self.assertIn("join", vocab)
        self.assertIn("join you", vocab)
        self.assertIn("mind", vocab)

    def test_repository_seeds_are_valid(self):
        content = contentlib.load_content(REPO_CONTENT)
        self.assertGreater(len(content.phrases), 0)
        tracks_with_frameworks = {f["track"] for f in content.frameworks}
        self.assertEqual(tracks_with_frameworks, set(contentlib.TRACKS))


class DictionaryTests(unittest.TestCase):
    def setUp(self):
        self.entries = list(dictionary.read_jsonl(FIXTURES / "kaikki_sample.jsonl"))

    def test_filters_to_wanted_words_and_dedupes(self):
        kept = dictionary.filter_entries(self.entries, {"join", "adversity", "thee"})
        self.assertEqual([(e["word"], e["pos"]) for e in kept], [("adversity", "noun"), ("join", "verb")])
        self.assertEqual(kept[1]["senses"][0]["gloss"], "To come into the company of.")

    def test_drops_obsolete_senses_and_dated_quotations(self):
        adversity = dictionary.filter_entries(self.entries, {"adversity"})[0]
        self.assertEqual(len(adversity["senses"]), 1)
        self.assertIsNone(adversity["senses"][0]["example"])
        self.assertEqual(adversity["ipaUK"], "/ədˈvɜːsɪti/")

    def test_drops_dated_synonyms(self):
        fun = dictionary.filter_entries(self.entries, {"fun"})[0]
        self.assertEqual(fun["synonyms"], ["enjoyment"])

    def test_phrase_entries_supported(self):
        ice = dictionary.filter_entries(self.entries, {"break the ice"})[0]
        self.assertEqual(ice["senses"][0]["tags"], ["idiomatic"])
        self.assertEqual(ice["synonyms"], ["get the ball rolling"])

    def test_sqlite_dictionary_row_matches_swift_decoder_keys(self):
        entries = dictionary.filter_entries(self.entries, {"break the ice"})
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "c.sqlite"
            contentlib.build_sqlite(contentlib.Content(dictionary=entries), out)
            import sqlite3
            row = sqlite3.connect(out).execute("SELECT ipa_us, senses_json, synonyms_json FROM dictionary").fetchone()
        self.assertEqual(row[0], "/ˌbɹeɪk ði ˈaɪs/")
        self.assertEqual(set(json.loads(row[1])[0]), {"gloss", "tags", "example"})  # DictionarySense fields
        self.assertEqual(json.loads(row[2]), ["get the ball rolling"])

    def test_coverage_report(self):
        kept = dictionary.filter_entries(self.entries, {"join", "fun", "adversity", "zebra"})
        report = dictionary.coverage(kept, ["adversity", "fun", "join", "zebra"])
        self.assertEqual(report["found"], 3)
        self.assertEqual(report["gloss"], 0.75)
        self.assertEqual(report["ipa"], 0.5)
        self.assertEqual(report["missing"], ["zebra"])


if __name__ == "__main__":
    unittest.main()
