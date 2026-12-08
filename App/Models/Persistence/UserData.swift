import Foundation
import SwiftData

// Progress context (PLAN §6.3): everything here is the user's own data, kept apart from the
// read-only content library so content updates never wipe learning history. Rows refer to
// content phrases by id only.

@Model
final class PhraseProgress {
    @Attribute(.unique) var phraseID: String
    var isFavorite: Bool = false
    var timesCorrect: Int = 0
    var timesWrong: Int = 0

    // ReviewState, flattened. `due == nil` means never studied.
    var ease: Double = ReviewState.startingEase
    var intervalDays: Double = 0
    var repetitions: Int = 0
    var lapses: Int = 0
    var due: Date?
    var lastReviewed: Date?

    init(phraseID: String) {
        self.phraseID = phraseID
    }

    var reviewState: ReviewState? {
        get {
            guard let due else { return nil }
            return ReviewState(ease: ease, intervalDays: intervalDays, repetitions: repetitions,
                               lapses: lapses, due: due, lastReviewed: lastReviewed)
        }
        set {
            guard let newValue else {
                due = nil
                return
            }
            ease = newValue.ease
            intervalDays = newValue.intervalDays
            repetitions = newValue.repetitions
            lapses = newValue.lapses
            due = newValue.due
            lastReviewed = newValue.lastReviewed
        }
    }
}

/// A sentence the user captured (收句匣). Becomes a `Phrase` with an id starting with `u-`.
@Model
final class UserPhrase {
    @Attribute(.unique) var id: String
    var text: String
    var trackRaw: String
    var meaningZh: String
    var note: String
    var createdAt: Date

    init(text: String, track: Track, meaningZh: String, note: String, createdAt: Date) {
        self.id = Phrase.userIDPrefix + UUID().uuidString
        self.text = text
        self.trackRaw = track.rawValue
        self.meaningZh = meaningZh
        self.note = note
        self.createdAt = createdAt
    }

    var asPhrase: Phrase {
        let track = Track(rawValue: trackRaw) ?? .smallTalk
        return Phrase(
            id: id, text: text, track: track, function: .reaction, register: track.defaultRegister,
            meaningZh: meaningZh.isEmpty ? "（尚未填寫中文意思）" : meaningZh,
            usageZh: note.isEmpty ? "自己收集的句子" : note,
            situation: note.isEmpty ? "A sentence you saved from \(track.titleZh)." : note,
            example: nil, cue: nil, keyChunk: nil, dialogue: []
        )
    }
}

@Model
final class PracticeDay {
    @Attribute(.unique) var dayKey: String
    var count: Int

    init(dayKey: String, count: Int = 0) {
        self.dayKey = dayKey
        self.count = count
    }
}

enum UserDataSchema {
    static let models: [any PersistentModel.Type] = [PhraseProgress.self, UserPhrase.self, PracticeDay.self]

    static func container(inMemory: Bool = false) throws -> ModelContainer {
        let schema = Schema(models)
        let configuration = ModelConfiguration(schema: schema, isStoredInMemoryOnly: inMemory)
        return try ModelContainer(for: schema, configurations: [configuration])
    }
}
