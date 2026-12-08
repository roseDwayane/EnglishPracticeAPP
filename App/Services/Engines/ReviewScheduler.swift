import Foundation

enum ReviewGrade: String, Codable, Sendable {
    case again   // 不會
    case good    // 會
    case easy    // 很熟
}

struct ReviewState: Codable, Hashable, Sendable {
    var ease: Double
    var intervalDays: Double
    var repetitions: Int
    var lapses: Int
    var due: Date
    var lastReviewed: Date?

    static let startingEase = 2.5
    static let minimumEase = 1.3

    static func new(now: Date) -> ReviewState {
        ReviewState(ease: startingEase, intervalDays: 0, repetitions: 0, lapses: 0, due: now, lastReviewed: nil)
    }

    func isDue(at now: Date) -> Bool { due <= now }
}

/// Simplified SM-2. Pure: time comes in as a parameter.
enum ReviewScheduler {
    /// A missed card comes back the same day, after this delay.
    static let relearnDelay: TimeInterval = 10 * 60

    static func review(_ state: ReviewState, grade: ReviewGrade, now: Date) -> ReviewState {
        var next = state
        next.lastReviewed = now

        switch grade {
        case .again:
            next.repetitions = 0
            next.lapses += 1
            next.ease = max(ReviewState.minimumEase, state.ease - 0.2)
            next.intervalDays = 0
            next.due = now.addingTimeInterval(relearnDelay)
            return next

        case .good:
            next.repetitions += 1
            switch next.repetitions {
            case 1: next.intervalDays = 1
            case 2: next.intervalDays = 3
            default: next.intervalDays = (max(state.intervalDays, 1) * state.ease).rounded()
            }

        case .easy:
            next.repetitions += 1
            next.ease = state.ease + 0.15
            if next.repetitions == 1 {
                next.intervalDays = 4
            } else {
                next.intervalDays = (max(state.intervalDays, 1) * state.ease * 1.3).rounded()
            }
        }

        next.due = now.addingTimeInterval(next.intervalDays * 86_400)
        return next
    }
}
