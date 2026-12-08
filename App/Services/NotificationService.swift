import Foundation
import UserNotifications

/// Adapter between the pure `NotificationPlanner` and `UNUserNotificationCenter`.
/// Rolling schedule: every reschedule replaces all of this app's pending requests.
@MainActor
final class NotificationService {
    static let phraseCategory = "PHRASE"
    static let meetingCategory = "MEETING"
    static let actionKnow = "KNOW"
    static let actionFavorite = "FAVORITE"
    static let actionPractice = "PRACTICE"
    static let phraseIDKey = "phraseID"

    private let center: UNUserNotificationCenter

    init(center: UNUserNotificationCenter = .current()) {
        self.center = center
    }

    func registerCategories() {
        let know = UNNotificationAction(identifier: Self.actionKnow, title: "記住了", options: [])
        let favorite = UNNotificationAction(identifier: Self.actionFavorite, title: "收藏", options: [])
        let practice = UNNotificationAction(identifier: Self.actionPractice, title: "練一下", options: [.foreground])
        let phrase = UNNotificationCategory(identifier: Self.phraseCategory, actions: [know, favorite, practice],
                                            intentIdentifiers: [], options: [])
        let meeting = UNNotificationCategory(identifier: Self.meetingCategory, actions: [], intentIdentifiers: [], options: [])
        center.setNotificationCategories([phrase, meeting])
    }

    func authorizationStatus() async -> UNAuthorizationStatus {
        await center.notificationSettings().authorizationStatus
    }

    @discardableResult
    func requestAuthorization() async -> Bool {
        (try? await center.requestAuthorization(options: [.alert, .sound, .badge])) ?? false
    }

    func pendingCount() async -> Int {
        await center.pendingNotificationRequests().count
    }

    /// Replaces every pending request with `plan`. Returns the items the system accepted
    /// (empty when notifications aren't authorized).
    @discardableResult
    func apply(plan: [PlannedNotification], phrase: (String) -> Phrase?, calendar: Calendar = .current) async -> [PlannedNotification] {
        center.removeAllPendingNotificationRequests()
        guard await authorizationStatus() == .authorized else { return [] }

        var added: [PlannedNotification] = []
        for item in plan {
            guard let content = makeContent(for: item, phrase: phrase) else { continue }
            let components = calendar.dateComponents([.year, .month, .day, .hour, .minute], from: item.fireDate)
            let trigger = UNCalendarNotificationTrigger(dateMatching: components, repeats: false)
            do {
                try await center.add(UNNotificationRequest(identifier: item.id, content: content, trigger: trigger))
                added.append(item)
            } catch {
                // The system refuses requests past its pending limit; stop early instead of failing loudly.
                break
            }
        }
        return added
    }

    private func makeContent(for item: PlannedNotification, phrase lookup: (String) -> Phrase?) -> UNNotificationContent? {
        let content = UNMutableNotificationContent()
        content.sound = .default
        switch item.kind {
        case let .expression(id, isReview, _):
            guard let phrase = lookup(id) else { return nil }
            content.title = phrase.text
            content.subtitle = isReview ? "複習 · \(phrase.track.titleZh)" : phrase.track.titleZh
            // The mini-dialogue goes in the body: a long-press on the banner expands it.
            var body = "\(phrase.usageZh)｜\(phrase.meaningZh)"
            if !phrase.dialogue.isEmpty {
                body += "\n\n" + phrase.dialogue.map { "\($0.speaker): \($0.line)" }.joined(separator: "\n")
            }
            content.body = body
            content.categoryIdentifier = Self.phraseCategory
            content.userInfo = [Self.phraseIDKey: id]
            content.threadIdentifier = phrase.track.rawValue
        case let .meeting(title):
            content.title = "10 分鐘後：\(title)"
            content.body = "用 Progress → Blockers → Next steps 在心裡預演一次。"
            content.categoryIdentifier = Self.meetingCategory
            content.threadIdentifier = "meeting"
        }
        return content
    }
}
