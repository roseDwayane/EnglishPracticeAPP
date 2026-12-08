import Foundation
import SQLite3

enum ContentStoreError: Error, LocalizedError {
    case missingResource
    case open(String)
    case query(String)

    var errorDescription: String? {
        switch self {
        case .missingResource: return "content.sqlite is missing from the app bundle."
        case .open(let m): return "Could not open content.sqlite: \(m)"
        case .query(let m): return "Content query failed: \(m)"
        }
    }
}

/// Read-only access to the bundled content library (built by `pipeline/build.py content`).
/// Phrases, frameworks and upgrades are small and loaded once; dictionary lookups hit SQLite.
final class ContentStore {
    let phrases: [Phrase]
    let frameworks: [Framework]
    let upgrades: [Upgrade]
    private let db: OpaquePointer
    private let phraseIndex: [String: Phrase]

    static func bundled(_ bundle: Bundle = .main) throws -> ContentStore {
        guard let url = bundle.url(forResource: "content", withExtension: "sqlite") else {
            throw ContentStoreError.missingResource
        }
        return try ContentStore(url: url)
    }

    init(url: URL) throws {
        var handle: OpaquePointer?
        guard sqlite3_open_v2(url.path, &handle, SQLITE_OPEN_READONLY, nil) == SQLITE_OK, let handle else {
            let message = handle.map { String(cString: sqlite3_errmsg($0)) } ?? "unknown error"
            sqlite3_close(handle)
            throw ContentStoreError.open(message)
        }
        db = handle
        let decoder = JSONDecoder()

        phrases = try Self.rows(db, """
            SELECT id, text, track, function, register, meaning_zh, usage_zh, situation,
                   example, cue, key_chunk, dialogue_json
            FROM phrases ORDER BY sort_order
            """) { row in
            guard let track = Track(rawValue: row.text(2)),
                  let function = PhraseFunction(rawValue: row.text(3)),
                  let register = Register(rawValue: row.text(4)) else { return nil }
            return Phrase(
                id: row.text(0), text: row.text(1), track: track, function: function, register: register,
                meaningZh: row.text(5), usageZh: row.text(6), situation: row.text(7),
                example: row.optionalText(8), cue: row.optionalText(9), keyChunk: row.optionalText(10),
                dialogue: (try? decoder.decode([DialogueLine].self, from: Data(row.text(11).utf8))) ?? []
            )
        }

        frameworks = try Self.rows(db, "SELECT id, track, name, summary_zh, steps_json FROM frameworks ORDER BY sort_order") { row in
            guard let track = Track(rawValue: row.text(1)) else { return nil }
            return Framework(
                id: row.text(0), track: track, name: row.text(2), summaryZh: row.text(3),
                steps: (try? decoder.decode([FrameworkStep].self, from: Data(row.text(4).utf8))) ?? []
            )
        }

        upgrades = try Self.rows(db, "SELECT id, track, plain, better, distractors_json, note_zh FROM upgrades ORDER BY sort_order") { row in
            guard let track = Track(rawValue: row.text(1)) else { return nil }
            return Upgrade(
                id: row.text(0), track: track, plain: row.text(2), better: row.text(3),
                distractors: (try? decoder.decode([String].self, from: Data(row.text(4).utf8))) ?? [],
                noteZh: row.text(5)
            )
        }

        phraseIndex = Dictionary(uniqueKeysWithValues: phrases.map { ($0.id, $0) })
    }

    deinit { sqlite3_close(db) }

    func phrase(id: String) -> Phrase? { phraseIndex[id] }

    func framework(for track: Track) -> Framework? { frameworks.first { $0.track == track } }

    /// Dictionary entries for a word or phrase (case-insensitive). Empty when the word isn't covered.
    func lookup(_ term: String) -> [DictionaryEntry] {
        let key = term.trimmingCharacters(in: .whitespacesAndNewlines.union(.punctuationCharacters)).lowercased()
        guard !key.isEmpty else { return [] }
        let decoder = JSONDecoder()
        return (try? Self.rows(db, "SELECT word, pos, ipa_us, ipa_uk, senses_json, synonyms_json FROM dictionary WHERE word = ?", bind: [key]) { row in
            DictionaryEntry(
                word: row.text(0), pos: row.text(1), ipaUS: row.optionalText(2), ipaUK: row.optionalText(3),
                senses: (try? decoder.decode([DictionarySense].self, from: Data(row.text(4).utf8))) ?? [],
                synonyms: (try? decoder.decode([String].self, from: Data(row.text(5).utf8))) ?? []
            )
        }) ?? []
    }

    func meta(_ key: String) -> String? {
        (try? Self.rows(db, "SELECT value FROM meta WHERE key = ?", bind: [key]) { $0.text(0) })?.first
    }

    // MARK: SQLite helpers

    struct Row {
        let statement: OpaquePointer
        func text(_ column: Int32) -> String { optionalText(column) ?? "" }
        func optionalText(_ column: Int32) -> String? {
            guard let cString = sqlite3_column_text(statement, column) else { return nil }
            return String(cString: cString)
        }
    }

    private static let transient = unsafeBitCast(-1, to: sqlite3_destructor_type.self)

    private static func rows<T>(_ db: OpaquePointer, _ sql: String, bind: [String] = [], map: (Row) -> T?) throws -> [T] {
        var statement: OpaquePointer?
        guard sqlite3_prepare_v2(db, sql, -1, &statement, nil) == SQLITE_OK, let statement else {
            throw ContentStoreError.query(String(cString: sqlite3_errmsg(db)))
        }
        defer { sqlite3_finalize(statement) }
        for (index, value) in bind.enumerated() {
            sqlite3_bind_text(statement, Int32(index + 1), value, -1, transient)
        }
        var result: [T] = []
        while true {
            let step = sqlite3_step(statement)
            if step == SQLITE_DONE { break }
            guard step == SQLITE_ROW else { throw ContentStoreError.query(String(cString: sqlite3_errmsg(db))) }
            if let value = map(Row(statement: statement)) { result.append(value) }
        }
        return result
    }
}
