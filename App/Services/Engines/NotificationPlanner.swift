import Foundation

struct MeetingSlot: Codable, Hashable, Identifiable, Sendable {
    var id: UUID = UUID()
    var title: String
    /// Calendar weekday: 1 = Sunday … 7 = Saturday.
    var weekday: Int
    /// Minutes after midnight.
    var minutes: Int
}

struct NotificationSettings: Codable, Equatable, Sendable {
    var enabled: Bool = true
    var perDay: Int = 5
    var windowStartMinutes: Int = 9 * 60
    var windowEndMinutes: Int = 21 * 60 + 30
    /// Work hours decide the register: professional inside, casual outside.
    var workStartMinutes: Int = 9 * 60
    var workEndMinutes: Int = 18 * 60
    var workWeekdays: Set<Int> = [2, 3, 4, 5, 6]
    var meetings: [MeetingSlot] = []
    var meetingLeadMinutes: Int = 10

    static let `default` = NotificationSettings()
}

struct PlannedNotification: Equatable, Sendable {
    enum Kind: Equatable, Sendable {
        case expression(id: String, isReview: Bool, register: Register)
        case meeting(title: String)
    }

    var id: String
    var fireDate: Date
    var kind: Kind
}

/// Candidate expression ids, each list already in priority order.
struct NotificationCandidates: Sendable {
    var new: [Register: [String]] = [:]
    var due: [Register: [String]] = [:]
}

/// Plans a rolling window of local notifications. Pure; the adapter hands the result to the system.
enum NotificationPlanner {
    /// iOS keeps a limited number of pending local requests (commonly cited as 64, unverified);
    /// stay below it with some headroom.
    static let defaultMaxPending = 60
    static let defaultHorizonDays = 7
    /// Positions (mod 5) that take a due review instead of a new expression → 60 % new, 40 % review.
    static let reviewPositions: Set<Int> = [1, 3]

    static func plan(
        settings: NotificationSettings,
        candidates: NotificationCandidates,
        now: Date,
        calendar: Calendar,
        maxPending: Int = defaultMaxPending,
        horizonDays: Int = defaultHorizonDays
    ) -> [PlannedNotification] {
        guard settings.enabled, maxPending > 0 else { return [] }
        let today = calendar.startOfDay(for: now)
        let days = (0..<horizonDays).compactMap { calendar.date(byAdding: .day, value: $0, to: today) }

        let meetings = meetingReminders(settings: settings, days: days, now: now, calendar: calendar)
            .prefix(maxPending)
        let budget = maxPending - meetings.count

        let slots = days.flatMap { slotTimes(settings: settings, day: $0, calendar: calendar) }
            .filter { $0 > now }
            .prefix(budget)

        var used = Set<String>()
        var cursors: [String: Int] = [:]
        func take(_ list: [String]?, key: String) -> String? {
            guard let list else { return nil }
            var index = cursors[key, default: 0]
            while index < list.count {
                let id = list[index]
                index += 1
                if !used.contains(id) {
                    cursors[key] = index
                    used.insert(id)
                    return id
                }
            }
            cursors[key] = index
            return nil
        }

        var planned: [PlannedNotification] = []
        for (position, slot) in slots.enumerated() {
            let register: Register = isWorkTime(slot, settings: settings, calendar: calendar) ? .professional : .casual
            let other: Register = register == .casual ? .professional : .casual
            let wantReview = reviewPositions.contains(position % 5)

            // Preferred pool first, then the other pool, then the other register.
            let order: [(Bool, Register)] = [
                (wantReview, register), (!wantReview, register),
                (wantReview, other), (!wantReview, other),
            ]
            for (isReview, reg) in order {
                let list = isReview ? candidates.due[reg] : candidates.new[reg]
                if let id = take(list, key: "\(isReview)-\(reg.rawValue)") {
                    planned.append(PlannedNotification(
                        id: "expr-\(stamp(slot))-\(id)",
                        fireDate: slot,
                        kind: .expression(id: id, isReview: isReview, register: reg)
                    ))
                    break
                }
            }
        }

        return (Array(meetings) + planned).sorted { $0.fireDate < $1.fireDate }
    }

    /// Evenly spaced fire times inside the daily window.
    static func slotTimes(settings: NotificationSettings, day: Date, calendar: Calendar) -> [Date] {
        let count = max(0, settings.perDay)
        guard count > 0 else { return [] }
        let start = settings.windowStartMinutes
        let end = max(start, settings.windowEndMinutes)
        let minutes: [Int] = count == 1
            ? [start]
            : (0..<count).map { start + ($0 * (end - start)) / (count - 1) }
        return minutes.compactMap { calendar.date(byAdding: .minute, value: $0, to: day) }
    }

    static func isWorkTime(_ date: Date, settings: NotificationSettings, calendar: Calendar) -> Bool {
        let weekday = calendar.component(.weekday, from: date)
        guard settings.workWeekdays.contains(weekday) else { return false }
        let comps = calendar.dateComponents([.hour, .minute], from: date)
        let minute = (comps.hour ?? 0) * 60 + (comps.minute ?? 0)
        return minute >= settings.workStartMinutes && minute < settings.workEndMinutes
    }

    static func meetingReminders(settings: NotificationSettings, days: [Date], now: Date, calendar: Calendar) -> [PlannedNotification] {
        var result: [PlannedNotification] = []
        for day in days {
            let weekday = calendar.component(.weekday, from: day)
            for meeting in settings.meetings where meeting.weekday == weekday {
                guard let fire = calendar.date(byAdding: .minute, value: meeting.minutes - settings.meetingLeadMinutes, to: day),
                      fire > now else { continue }
                result.append(PlannedNotification(
                    id: "meet-\(stamp(fire))-\(meeting.id.uuidString)",
                    fireDate: fire,
                    kind: .meeting(title: meeting.title)
                ))
            }
        }
        return result.sorted { $0.fireDate < $1.fireDate }
    }

    private static func stamp(_ date: Date) -> String {
        String(Int(date.timeIntervalSince1970 / 60))
    }
}
