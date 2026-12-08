import XCTest
@testable import EnglishPractice

/// Reads the real bundled content.sqlite (app-hosted tests share the app bundle).
final class ContentStoreTests: XCTestCase {
    var store: ContentStore!

    override func setUpWithError() throws {
        store = try ContentStore.bundled()
    }

    func testLoadsEverythingTheMetaTableClaims() {
        XCTAssertEqual(String(store.phrases.count), store.meta("phrase_count"))
        XCTAssertEqual(String(store.frameworks.count), store.meta("framework_count"))
        XCTAssertEqual(String(store.upgrades.count), store.meta("upgrade_count"))
        XCTAssertEqual(store.meta("schema_version"), "1")
    }

    func testEveryTrackHasPhrasesAndAFramework() {
        for track in Track.allCases {
            XCTAssertFalse(store.phrases.filter { $0.track == track }.isEmpty, "\(track) has no phrases")
            XCTAssertNotNil(store.framework(for: track), "\(track) has no framework")
        }
    }

    func testPhrasesDecodeFully() throws {
        let phrase = try XCTUnwrap(store.phrase(id: "st-001"))
        XCTAssertEqual(phrase.text, "Mind if I join you?")
        XCTAssertEqual(phrase.register, .casual)
        XCTAssertEqual(phrase.dialogue.count, 2)
        XCTAssertFalse(store.phrases.contains { $0.dialogue.count < 2 })
    }

    func testEverySeedCanBecomeAContextAndGapQuestion() {
        var rng = SeededGenerator(seed: 42)
        for phrase in store.phrases {
            XCTAssertNotNil(QuizEngine.question(kind: .context, for: phrase, pool: store.phrases, using: &rng), phrase.id)
            if phrase.keyChunk != nil {
                XCTAssertNotNil(QuizEngine.question(kind: .gap, for: phrase, pool: store.phrases, using: &rng), phrase.id)
            }
            if phrase.cue != nil {
                XCTAssertNotNil(QuizEngine.question(kind: .respond, for: phrase, pool: store.phrases, using: &rng), phrase.id)
            }
        }
        for upgrade in store.upgrades {
            XCTAssertNotNil(QuizEngine.question(for: upgrade, using: &rng), upgrade.id)
        }
    }

    func testUnknownWordLookupIsEmpty() {
        XCTAssertTrue(store.lookup("zzzz-not-a-word").isEmpty)
        XCTAssertTrue(store.lookup("   ").isEmpty)
    }
}
