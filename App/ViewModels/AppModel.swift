import Foundation
import Observation
import SwiftData

/// Root application state: wires the content library, user progress, settings and
/// system adapters together. Views read from here; business rules live in the engines.
@Observable
@MainActor
final class AppModel {
    let content: ContentStore?
    let contentError: String?
    let progress: ProgressStore
    let settings: SettingsStore
    let notifications: NotificationService
    let speech: SpeechService
    let container: ModelContainer

    /// Set by the notification "練一下" action; the root view presents it.
    var pendingPhraseID: String?
    private(set) var lastScheduledCount: Int?

    init(container: ModelContainer, content: Result<ContentStore, Error>, settings: SettingsStore? = nil) {
        self.container = container
        switch content {
        case .success(let store):
            self.content = store
            self.contentError = nil
        case .failure(let error):
            self.content = nil
            self.contentError = error.localizedDescription
        }
        self.progress = ProgressStore(context: container.mainContext)
        self.settings = settings ?? SettingsStore()
        self.notifications = NotificationService()
        self.speech = SpeechService()
    }

    static func live() -> AppModel {
        let container: ModelContainer
        // UI tests pass `-uiTesting` so each run starts from a clean, throwaway store.
        let inMemory = ProcessInfo.processInfo.arguments.contains("-uiTesting")
        do {
            container = try UserDataSchema.container(inMemory: inMemory)
        } catch {
            // A broken store must not brick the app; fall back to memory and keep going.
            container = try! UserDataSchema.container(inMemory: true)
        }
        return AppModel(container: container, content: Result { try ContentStore.bundled() })
    }

    // MARK: Phrases

    /// Content-library phrases followed by the user's captured ones.
    var allPhrases: [Phrase] { (content?.phrases ?? []) + progress.userPhrases }

    func phrase(id: String) -> Phrase? {
        content?.phrase(id: id) ?? progress.userPhrases.first { $0.id == id }
    }

    func todaysPhrases(now: Date = .now) -> [Phrase] {
        StudyPlanner.todaysExpressions(all: allPhrases, states: progress.states, now: now)
    }

    /// Due cards first, then new ones, capped for a flash-card or quiz session.
    func studyDeck(limit: Int = 20, now: Date = .now) -> [Phrase] {
        StudyPlanner.todaysExpressions(all: allPhrases, states: progress.states, now: now, count: limit)
    }

    func speak(_ text: String) { speech.speak(text, accent: settings.accent) }

    // MARK: Notifications

    private static let lastPlanKey = "notifications.lastPlan.v1"

    /// New phrases whose notification already fired count as introduced: they move into the
    /// review pool instead of being pushed again as "new" on the next rolling reschedule.
    private func introduceDeliveredPhrases(now: Date) {
        let defaults = UserDefaults.standard
        guard let data = defaults.data(forKey: Self.lastPlanKey),
              let lastPlan = try? JSONDecoder().decode([String: Date].self, from: data) else { return }
        for (phraseID, fireDate) in lastPlan where fireDate <= now {
            progress.introduce(phraseID: phraseID, at: fireDate)
        }
    }

    private func rememberNewPhrases(in plan: [PlannedNotification]) {
        var map: [String: Date] = [:]
        for item in plan {
            if case let .expression(id, false, _) = item.kind { map[id] = item.fireDate }
        }
        if let data = try? JSONEncoder().encode(map) {
            UserDefaults.standard.set(data, forKey: Self.lastPlanKey)
        }
    }

    func rescheduleNotifications(now: Date = .now) async {
        let calendar = Calendar.current
        introduceDeliveredPhrases(now: now)
        let horizonEnd = calendar.date(byAdding: .day, value: NotificationPlanner.defaultHorizonDays, to: now) ?? now
        let candidates = StudyPlanner.notificationCandidates(all: allPhrases, states: progress.states, until: horizonEnd)
        let plan = NotificationPlanner.plan(settings: settings.notifications, candidates: candidates, now: now, calendar: calendar)
        let accepted = await notifications.apply(plan: plan, phrase: { [weak self] in self?.phrase(id: $0) }, calendar: calendar)
        // Only requests the system actually holds can be delivered; remember just those.
        rememberNewPhrases(in: accepted)
        lastScheduledCount = accepted.count
    }

    func handleNotificationAction(_ action: String, phraseID: String) {
        switch action {
        case NotificationService.actionKnow:
            progress.record(phraseID: phraseID, grade: .good)
        case NotificationService.actionFavorite:
            progress.setFavorite(phraseID, true)
        default:
            // "練一下" or a plain tap: open the phrase.
            pendingPhraseID = phraseID
        }
    }
}
