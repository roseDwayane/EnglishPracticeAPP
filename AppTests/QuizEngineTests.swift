import XCTest
@testable import EnglishPractice

final class QuizEngineTests: XCTestCase {
    let pool: [Phrase] = [
        Fixtures.expression("a", "Mind if I join you?", function: .opening, cue: "Hey, is this seat free?", keyChunk: "join you"),
        Fixtures.expression("b", "That sounds like a lot of fun.", function: .responding, cue: "I went hiking last weekend.", keyChunk: "a lot of fun"),
        Fixtures.expression("c", "What got you into that?", function: .extending, keyChunk: "got you into"),
        Fixtures.expression("d", "I'll let you get back to it.", function: .closing, keyChunk: "get back to"),
        Fixtures.expression("e", "On a totally different note,", function: .transition, keyChunk: "different note"),
        Fixtures.expression("f", "Catch you later!", function: .closing, keyChunk: "Catch you"),
    ]

    func assertWellFormed(_ q: QuizQuestion, file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertEqual(q.options.count, 3, file: file, line: line)
        XCTAssertEqual(Set(q.options.map { $0.lowercased() }).count, 3, "options must be distinct", file: file, line: line)
        XCTAssertTrue((0..<3).contains(q.correctIndex), file: file, line: line)
    }

    func testRespondUsesCueAndExpressionAsAnswer() throws {
        var rng = SeededGenerator(seed: 1)
        let q = try XCTUnwrap(QuizEngine.question(kind: .respond, for: pool[0], pool: pool, using: &rng))
        assertWellFormed(q)
        XCTAssertEqual(q.prompt, "Hey, is this seat free?")
        XCTAssertEqual(q.correctOption, "Mind if I join you?")
        XCTAssertEqual(q.expressionID, "a")
    }

    func testRespondDistractorsCannotPassAsReplies() throws {
        // b is a "responding" phrase; c ("What got you into that?") would also be a fine reply, so it must never appear.
        for seed in 0..<20 {
            var rng = SeededGenerator(seed: UInt64(seed))
            let q = try XCTUnwrap(QuizEngine.question(kind: .respond, for: pool[1], pool: pool, using: &rng))
            let wrong = q.options.enumerated().filter { $0.offset != q.correctIndex }.map(\.element)
            for option in wrong {
                let function = try XCTUnwrap(pool.first { $0.text == option }?.function)
                XCTAssertTrue(QuizEngine.notAReply.contains(function), option)
            }
        }
    }

    func testRespondWithoutCueIsSkipped() {
        var rng = SeededGenerator(seed: 1)
        XCTAssertNil(QuizEngine.question(kind: .respond, for: pool[2], pool: pool, using: &rng))
    }

    func testContextOptionsAreUsages() throws {
        var rng = SeededGenerator(seed: 2)
        let q = try XCTUnwrap(QuizEngine.question(kind: .context, for: pool[1], pool: pool, using: &rng))
        assertWellFormed(q)
        XCTAssertEqual(q.prompt, "That sounds like a lot of fun.")
        XCTAssertEqual(q.correctOption, "使用時機b")
    }

    func testGapBlanksKeyChunk() throws {
        var rng = SeededGenerator(seed: 3)
        let q = try XCTUnwrap(QuizEngine.question(kind: .gap, for: pool[2], pool: pool, using: &rng))
        assertWellFormed(q)
        XCTAssertEqual(q.prompt, "What ____ that?")
        XCTAssertEqual(q.correctOption, "got you into")
    }

    func testGapWithChunkNotInTextIsSkipped() {
        var broken = pool[0]
        broken.keyChunk = "not present"
        var rng = SeededGenerator(seed: 3)
        XCTAssertNil(QuizEngine.question(kind: .gap, for: broken, pool: pool, using: &rng))
    }

    func testTooFewDistractorsYieldsNil() {
        var rng = SeededGenerator(seed: 4)
        XCTAssertNil(QuizEngine.question(kind: .gap, for: pool[0], pool: [pool[0], pool[1]], using: &rng))
    }

    func testUpgradeQuestion() throws {
        let up = Upgrade(id: "u1", track: .meeting, plain: "We are late.", better: "We're running a bit behind schedule.",
                         distractors: ["We are being late.", "We late now.", "We're running a bit behind schedule."], noteZh: "")
        var rng = SeededGenerator(seed: 5)
        let q = try XCTUnwrap(QuizEngine.question(for: up, using: &rng))
        assertWellFormed(q)
        XCTAssertEqual(q.correctOption, up.better)
    }

    func testCorrectPositionVaries() {
        var positions = Set<Int>()
        for seed in 0..<30 {
            var rng = SeededGenerator(seed: UInt64(seed))
            if let q = QuizEngine.question(kind: .gap, for: pool[2], pool: pool, using: &rng) {
                positions.insert(q.correctIndex)
            }
        }
        XCTAssertEqual(positions, [0, 1, 2])
    }

    func testSessionRespectsCountAndSkipsMissingMaterial() {
        var rng = SeededGenerator(seed: 6)
        let qs = QuizEngine.session(kinds: [.respond, .gap], targets: pool, pool: pool, upgrades: [], count: 10, using: &rng)
        XCTAssertEqual(qs.count, pool.count)
        XCTAssertEqual(Set(qs.compactMap(\.expressionID)).count, pool.count, "each target is used once")
        qs.forEach { assertWellFormed($0) }
        let respondIDs = qs.filter { $0.kind == .respond }.compactMap(\.expressionID)
        XCTAssertFalse(respondIDs.isEmpty)
        XCTAssertTrue(Set(respondIDs).isSubset(of: ["a", "b"]), "only a and b have cues")
    }

    func testSessionIsDeterministicForSeed() {
        var r1 = SeededGenerator(seed: 9), r2 = SeededGenerator(seed: 9)
        let a = QuizEngine.session(kinds: QuizKind.allCases, targets: pool, pool: pool, upgrades: [], count: 6, using: &r1)
        let b = QuizEngine.session(kinds: QuizKind.allCases, targets: pool, pool: pool, upgrades: [], count: 6, using: &r2)
        XCTAssertEqual(a, b)
    }
}
