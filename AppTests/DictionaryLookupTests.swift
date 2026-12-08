import SQLite3
import XCTest
@testable import EnglishPractice

/// The bundled database has no dictionary rows yet, so this builds a temp database with one row in the
/// exact format `pipeline/contentlib.py` writes (sorted-key compact JSON) and reads it back.
final class DictionaryLookupTests: XCTestCase {
    var url: URL!

    override func setUpWithError() throws {
        url = FileManager.default.temporaryDirectory.appendingPathComponent("dict-\(UUID().uuidString).sqlite")
        var db: OpaquePointer?
        XCTAssertEqual(sqlite3_open(url.path, &db), SQLITE_OK)
        defer { sqlite3_close(db) }
        let sql = """
        CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE phrases (id TEXT PRIMARY KEY, text TEXT NOT NULL, track TEXT NOT NULL, function TEXT NOT NULL,
            register TEXT NOT NULL, meaning_zh TEXT NOT NULL, usage_zh TEXT NOT NULL, situation TEXT NOT NULL,
            example TEXT, cue TEXT, key_chunk TEXT, dialogue_json TEXT NOT NULL, sort_order INTEGER NOT NULL);
        CREATE TABLE frameworks (id TEXT PRIMARY KEY, track TEXT NOT NULL, name TEXT NOT NULL, summary_zh TEXT NOT NULL,
            steps_json TEXT NOT NULL, sort_order INTEGER NOT NULL);
        CREATE TABLE upgrades (id TEXT PRIMARY KEY, track TEXT NOT NULL, plain TEXT NOT NULL, better TEXT NOT NULL,
            distractors_json TEXT NOT NULL, note_zh TEXT NOT NULL, sort_order INTEGER NOT NULL);
        CREATE TABLE dictionary (word TEXT NOT NULL, pos TEXT NOT NULL, ipa_us TEXT, ipa_uk TEXT,
            senses_json TEXT NOT NULL, synonyms_json TEXT NOT NULL, PRIMARY KEY (word, pos));
        INSERT INTO dictionary VALUES ('break the ice', 'verb', '/ˌbɹeɪk ði ˈaɪs/', NULL,
            '[{"example":"He told a joke to break the ice.","gloss":"To initiate social interaction.","tags":["idiomatic"]}]',
            '["get the ball rolling"]');
        INSERT INTO dictionary VALUES ('adversity', 'noun', '/ədˈvɝsəti/', '/ədˈvɜːsɪti/',
            '[{"example":null,"gloss":"An adverse event or circumstance.","tags":["countable"]}]', '[]');
        """
        XCTAssertEqual(sqlite3_exec(db, sql, nil, nil, nil), SQLITE_OK)
    }

    override func tearDownWithError() throws {
        try? FileManager.default.removeItem(at: url)
    }

    func testLookupDecodesPipelineFormat() throws {
        let store = try ContentStore(url: url)
        let entry = try XCTUnwrap(store.lookup("Break the ice").first)
        XCTAssertEqual(entry.pos, "verb")
        XCTAssertEqual(entry.ipaUS, "/ˌbɹeɪk ði ˈaɪs/")
        XCTAssertNil(entry.ipaUK)
        XCTAssertEqual(entry.senses, [DictionarySense(gloss: "To initiate social interaction.", tags: ["idiomatic"],
                                                      example: "He told a joke to break the ice.")])
        XCTAssertEqual(entry.synonyms, ["get the ball rolling"])
    }

    func testLookupTrimsPunctuationAndHandlesNullExample() throws {
        let store = try ContentStore(url: url)
        let entry = try XCTUnwrap(store.lookup("adversity,").first)
        XCTAssertNil(entry.senses.first?.example)
        XCTAssertEqual(entry.ipaUK, "/ədˈvɜːsɪti/")
    }
}
