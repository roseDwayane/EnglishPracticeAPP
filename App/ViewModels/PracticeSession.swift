import Foundation
import Observation

/// One run of the three-option game. Grades flow back into the review scheduler.
@Observable
@MainActor
final class QuizSession {
    enum Phase: Equatable {
        case answering
        case feedback(chosen: Int)
        case finished
    }

    let questions: [QuizQuestion]
    private(set) var index = 0
    private(set) var phase: Phase = .answering
    private(set) var correctCount = 0
    private(set) var missed: [QuizQuestion] = []
    private let record: (String, ReviewGrade) -> Void

    init(questions: [QuizQuestion], record: @escaping (String, ReviewGrade) -> Void) {
        self.questions = questions
        self.record = record
        if questions.isEmpty { phase = .finished }
    }

    var current: QuizQuestion? { questions.indices.contains(index) ? questions[index] : nil }
    var progress: Double { questions.isEmpty ? 1 : Double(index) / Double(questions.count) }

    func choose(_ option: Int) {
        guard phase == .answering, let question = current else { return }
        let correct = option == question.correctIndex
        if correct { correctCount += 1 } else { missed.append(question) }
        // Wrong answers go straight back into review (PLAN §13 default).
        if let id = question.expressionID { record(id, correct ? .good : .again) }
        phase = .feedback(chosen: option)
    }

    func next() {
        guard case .feedback = phase else { return }
        index += 1
        phase = index < questions.count ? .answering : .finished
    }
}

/// A flash-card deck: front is the situation, back the phrase. Swipe right = know, left = don't.
@Observable
@MainActor
final class FlashcardSession {
    let deck: [Phrase]
    private(set) var index = 0
    var isFlipped = false
    private(set) var known = 0
    private(set) var unknown = 0
    private let record: (String, ReviewGrade) -> Void

    init(deck: [Phrase], record: @escaping (String, ReviewGrade) -> Void) {
        self.deck = deck
        self.record = record
    }

    var current: Phrase? { deck.indices.contains(index) ? deck[index] : nil }
    var isFinished: Bool { index >= deck.count }

    func grade(_ grade: ReviewGrade) {
        guard let card = current else { return }
        record(card.id, grade)
        if grade == .again { unknown += 1 } else { known += 1 }
        isFlipped = false
        index += 1
    }
}
