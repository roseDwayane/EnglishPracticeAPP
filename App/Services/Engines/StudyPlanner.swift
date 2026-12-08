import Foundation

/// Streak arithmetic over local day keys ("yyyy-MM-dd").
enum StreakCalculator {
    static func dayKey(for date: Date, calendar: Calendar) -> String {
        let c = calendar.dateComponents([.year, .month, .day], from: date)
        return String(format: "%04d-%02d-%02d", c.year ?? 0, c.month ?? 0, c.day ?? 0)
    }

    /// Consecutive practice days ending today, or ending yesterday if today has no practice yet
    /// (the streak is still alive until the day is over).
    static func current(practiceDays: Set<String>, today: Date, calendar: Calendar) -> Int {
        var day = calendar.startOfDay(for: today)
        if !practiceDays.contains(dayKey(for: day, calendar: calendar)) {
            guard let yesterday = calendar.date(byAdding: .day, value: -1, to: day) else { return 0 }
            day = yesterday
        }
        var count = 0
        while practiceDays.contains(dayKey(for: day, calendar: calendar)) {
            count += 1
            guard let previous = calendar.date(byAdding: .day, value: -1, to: day) else { break }
            day = previous
        }
        return count
    }

    static func longest(practiceDays: Set<String>, calendar: Calendar) -> Int {
        let dates = practiceDays.compactMap { date(fromKey: $0, calendar: calendar) }.sorted()
        var best = 0
        var run = 0
        var previous: Date?
        for date in dates {
            if let previous, let next = calendar.date(byAdding: .day, value: 1, to: previous),
               calendar.isDate(next, inSameDayAs: date) {
                run += 1
            } else {
                run = 1
            }
            best = max(best, run)
            previous = date
        }
        return best
    }

    static func date(fromKey key: String, calendar: Calendar) -> Date? {
        let parts = key.split(separator: "-").compactMap { Int($0) }
        guard parts.count == 3 else { return nil }
        return calendar.date(from: DateComponents(year: parts[0], month: parts[1], day: parts[2]))
    }
}

/// Picks what to study today and what goes into notifications.
enum StudyPlanner {
    /// Tracks written first and most completely (PLAN §13).
    static let priorityTracks: [Track] = [.smallTalk, .meeting]

    /// Due reviews first (earliest due first), then new expressions from priority tracks, then the rest.
    static func todaysExpressions(
        all: [Phrase],
        states: [String: ReviewState],
        now: Date,
        count: Int = 5
    ) -> [Phrase] {
        let due = all
            .filter { states[$0.id]?.isDue(at: now) == true }
            .sorted { (states[$0.id]?.due ?? now) < (states[$1.id]?.due ?? now) }
        let fresh = newExpressions(all: all, states: states)
        return Array((due + fresh).prefix(count))
    }

    /// Never-studied expressions, priority tracks first, otherwise in content order.
    static func newExpressions(all: [Phrase], states: [String: ReviewState]) -> [Phrase] {
        let unseen = all.filter { states[$0.id] == nil }
        let rank: (Phrase) -> Int = { e in
            priorityTracks.firstIndex(of: e.track) ?? priorityTracks.count
        }
        return unseen.enumerated()
            .sorted { lhs, rhs in
                let (l, r) = (rank(lhs.element), rank(rhs.element))
                return l != r ? l < r : lhs.offset < rhs.offset
            }
            .map(\.element)
    }

    /// Splits expressions into new/due pools per register for the notification planner.
    /// "Due" covers everything due before the end of the planning horizon.
    static func notificationCandidates(
        all: [Phrase],
        states: [String: ReviewState],
        until horizonEnd: Date
    ) -> NotificationCandidates {
        var candidates = NotificationCandidates()
        for e in newExpressions(all: all, states: states) {
            candidates.new[e.register, default: []].append(e.id)
        }
        let due = all
            .filter { (states[$0.id]?.due).map { $0 <= horizonEnd } ?? false }
            .sorted { (states[$0.id]!.due) < (states[$1.id]!.due) }
        for e in due {
            candidates.due[e.register, default: []].append(e.id)
        }
        return candidates
    }
}

/// Builds the copy-paste prompts handed to Gemini (PLAN §7). No network involved.
enum GeminiBriefBuilder {
    static let smallTalkScenes = [
        "a coffee break in the lab",
        "a poster session at an academic conference",
        "a casual party with friends of friends",
    ]

    static func smallTalk(expressions: [Phrase], scene: String) -> String {
        let phrases = expressions.map { "- \($0.text)" }.joined(separator: "\n")
        return """
        Let's practise small talk in English. Play a friendly person I just met at \(scene). \
        I'm a graduate researcher and a non-native speaker.

        Rules:
        1. Keep each of your turns short (1–2 sentences) and end most turns with a question.
        2. Guide the conversation so I get natural chances to use these expressions:
        \(phrases)
        3. Use the FORD topics (Family, Occupation, Recreation, Dreams) when the chat stalls.
        4. Don't correct me mid-conversation. After about 10 turns, stop and give feedback:
           - which target expressions I used, and whether naturally;
           - up to 3 sentences of mine rewritten the way a native speaker would say them;
           - one expression I should practise next.

        Start with the first line now.
        """
    }
}
