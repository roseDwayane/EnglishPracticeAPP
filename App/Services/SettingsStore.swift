import Foundation
import Observation

/// User preferences persisted in UserDefaults (small, no need for SwiftData).
@Observable
@MainActor
final class SettingsStore {
    private let defaults: UserDefaults
    private static let notificationKey = "settings.notifications.v1"
    private static let accentKey = "settings.accent"

    var notifications: NotificationSettings {
        didSet { persist() }
    }

    var accent: Accent {
        didSet { defaults.set(accent.rawValue, forKey: Self.accentKey) }
    }

    init(defaults: UserDefaults = .standard) {
        self.defaults = defaults
        if let data = defaults.data(forKey: Self.notificationKey),
           let decoded = try? JSONDecoder().decode(NotificationSettings.self, from: data) {
            notifications = decoded
        } else {
            notifications = .default
        }
        accent = Accent(rawValue: defaults.string(forKey: Self.accentKey) ?? "") ?? .american
    }

    private func persist() {
        if let data = try? JSONEncoder().encode(notifications) {
            defaults.set(data, forKey: Self.notificationKey)
        }
    }
}
