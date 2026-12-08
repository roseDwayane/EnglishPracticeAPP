import Foundation
import Observation
import SwiftData

/// Application-layer façade over the user's SwiftData store. Keeps small in-memory caches
/// so views and engines read plain values instead of live models.
@Observable
@MainActor
final class ProgressStore {
    private let context: ModelContext
    private let calendar: Calendar

    private(set) var states: [String: ReviewState] = [:]
    private(set) var favorites: Set<String> = []
    private(set) var userPhrases: [Phrase] = []
    private(set) var practiceDays: Set<String> = []
    private(set) var practicedToday = 0

    init(context: ModelContext, calendar: Calendar = .current) {
        self.context = context
        self.calendar = calendar
        reload()
    }

    func reload(now: Date = .now) {
        let progress = (try? context.fetch(FetchDescriptor<PhraseProgress>())) ?? []
        states = Dictionary(uniqueKeysWithValues: progress.compactMap { p in p.reviewState.map { (p.phraseID, $0) } })
        favorites = Set(progress.filter(\.isFavorite).map(\.phraseID))

        let users = (try? context.fetch(FetchDescriptor<UserPhrase>(sortBy: [SortDescriptor(\.createdAt, order: .reverse)]))) ?? []
        userPhrases = users.map(\.asPhrase)

        let days = (try? context.fetch(FetchDescriptor<PracticeDay>())) ?? []
        practiceDays = Set(days.filter { $0.count > 0 }.map(\.dayKey))
        let todayKey = StreakCalculator.dayKey(for: now, calendar: calendar)
        practicedToday = days.first { $0.dayKey == todayKey }?.count ?? 0
    }

    // MARK: Review

    func record(phraseID: String, grade: ReviewGrade, now: Date = .now) {
        let progress = fetchOrCreateProgress(phraseID)
        let current = progress.reviewState ?? .new(now: now)
        progress.reviewState = ReviewScheduler.review(current, grade: grade, now: now)
        if grade == .again { progress.timesWrong += 1 } else { progress.timesCorrect += 1 }
        bumpPracticeDay(now: now)
        save(now: now)
    }

    /// Puts a phrase into the review queue without grading it (e.g. a freshly captured sentence).
    func scheduleNow(phraseID: String, now: Date = .now) {
        let progress = fetchOrCreateProgress(phraseID)
        if progress.reviewState == nil { progress.reviewState = .new(now: now) }
        save(now: now)
    }

    /// Marks a phrase as seen once (e.g. its notification fired): first review is due a day later.
    /// No-op if the phrase already has a review state.
    func introduce(phraseID: String, at date: Date) {
        let progress = fetchOrCreateProgress(phraseID)
        guard progress.reviewState == nil else { return }
        var state = ReviewState.new(now: date)
        state.due = date.addingTimeInterval(86_400)
        progress.reviewState = state
        save()
    }

    func dueCount(among phrases: [Phrase], now: Date = .now) -> Int {
        phrases.filter { states[$0.id]?.isDue(at: now) == true }.count
    }

    // MARK: Favorites

    func isFavorite(_ phraseID: String) -> Bool { favorites.contains(phraseID) }

    func setFavorite(_ phraseID: String, _ value: Bool) {
        fetchOrCreateProgress(phraseID).isFavorite = value
        save()
    }

    func toggleFavorite(_ phraseID: String) { setFavorite(phraseID, !isFavorite(phraseID)) }

    // MARK: Capture inbox

    @discardableResult
    func addUserPhrase(text: String, track: Track, meaningZh: String, note: String, now: Date = .now) -> Phrase {
        let model = UserPhrase(text: text.trimmingCharacters(in: .whitespacesAndNewlines), track: track,
                               meaningZh: meaningZh.trimmingCharacters(in: .whitespacesAndNewlines),
                               note: note.trimmingCharacters(in: .whitespacesAndNewlines), createdAt: now)
        context.insert(model)
        let progress = fetchOrCreateProgress(model.id)
        progress.reviewState = .new(now: now)   // due immediately: shows up today
        save(now: now)
        return model.asPhrase
    }

    func deleteUserPhrase(id: String) {
        try? context.delete(model: UserPhrase.self, where: #Predicate { $0.id == id })
        try? context.delete(model: PhraseProgress.self, where: #Predicate { $0.phraseID == id })
        save()
    }

    // MARK: Streak

    func currentStreak(now: Date = .now) -> Int {
        StreakCalculator.current(practiceDays: practiceDays, today: now, calendar: calendar)
    }

    func longestStreak() -> Int {
        StreakCalculator.longest(practiceDays: practiceDays, calendar: calendar)
    }

    // MARK: Private

    private func fetchOrCreateProgress(_ phraseID: String) -> PhraseProgress {
        var descriptor = FetchDescriptor<PhraseProgress>(predicate: #Predicate { $0.phraseID == phraseID })
        descriptor.fetchLimit = 1
        if let existing = try? context.fetch(descriptor).first { return existing }
        let created = PhraseProgress(phraseID: phraseID)
        context.insert(created)
        return created
    }

    private func bumpPracticeDay(now: Date) {
        let key = StreakCalculator.dayKey(for: now, calendar: calendar)
        var descriptor = FetchDescriptor<PracticeDay>(predicate: #Predicate { $0.dayKey == key })
        descriptor.fetchLimit = 1
        if let day = try? context.fetch(descriptor).first {
            day.count += 1
        } else {
            context.insert(PracticeDay(dayKey: key, count: 1))
        }
    }

    private func save(now: Date = .now) {
        try? context.save()
        reload(now: now)
    }
}
