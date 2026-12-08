import SwiftData
import SwiftUI
import UserNotifications

@main
struct EnglishPracticeApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate
    @Environment(\.scenePhase) private var scenePhase

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(appDelegate.model)
                .modelContainer(appDelegate.model.container)
                .preferredColorScheme(.dark)
        }
        .onChange(of: scenePhase) { _, phase in
            // Rolling schedule: top the queue up every time the app comes to the foreground.
            if phase == .active {
                Task { await appDelegate.model.rescheduleNotifications() }
            }
        }
    }
}

/// Owns the model so notification actions can be handled even when the app is launched
/// in the background by a tap on "記住了" or "收藏".
final class AppDelegate: NSObject, UIApplicationDelegate, UNUserNotificationCenterDelegate {
    @MainActor lazy var model = AppModel.live()

    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        let center = UNUserNotificationCenter.current()
        center.delegate = self
        MainActor.assumeIsolated { model.notifications.registerCategories() }
        return true
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([.banner, .list, .sound])
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                didReceive response: UNNotificationResponse,
                                withCompletionHandler completionHandler: @escaping () -> Void) {
        let action = response.actionIdentifier
        let phraseID = response.notification.request.content.userInfo[NotificationService.phraseIDKey] as? String
        Task { @MainActor in
            if let phraseID {
                model.handleNotificationAction(action, phraseID: phraseID)
            }
            completionHandler()
        }
    }
}
