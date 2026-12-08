import XCTest
@testable import EnglishPractice

@MainActor
final class PracticeSessionTests: XCTestCase {
    func question(_ id: String, correct: Int) -> QuizQuestion {
        QuizQuestion(id: id, kind: .gap, prompt: "p", options: ["a", "b", "c"], correctIndex: correct,
                     expressionID: id, answerText: "a", example: nil)
    }

    func testQuizRecordsGoodAndAgain() {
        var recorded: [(String, ReviewGrade)] = []
        let session = QuizSession(questions: [question("x", correct: 0), question("y", correct: 2)]) { recorded.append(($0, $1)) }
        session.choose(0)
        session.choose(1) // ignored while showing feedback
        session.next()
        session.choose(0)
        session.next()
        XCTAssertEqual(session.phase, .finished)
        XCTAssertEqual(session.correctCount, 1)
        XCTAssertEqual(recorded.map(\.0), ["x", "y"])
        XCTAssertEqual(recorded.map(\.1), [.good, .again])
        XCTAssertEqual(session.missed.map(\.id), ["y"])
    }

    func testEmptyQuizIsFinished() {
        XCTAssertEqual(QuizSession(questions: []) { _, _ in }.phase, .finished)
    }

    func testFlashcardsGradeAndAdvance() {
        var grades: [ReviewGrade] = []
        let deck = [Fixtures.expression("a", "one"), Fixtures.expression("b", "two")]
        let session = FlashcardSession(deck: deck) { _, g in grades.append(g) }
        session.isFlipped = true
        session.grade(.good)
        XCTAssertFalse(session.isFlipped)
        session.grade(.again)
        XCTAssertTrue(session.isFinished)
        XCTAssertEqual(grades, [.good, .again])
        XCTAssertEqual(session.known, 1)
        XCTAssertEqual(session.unknown, 1)
    }
}
