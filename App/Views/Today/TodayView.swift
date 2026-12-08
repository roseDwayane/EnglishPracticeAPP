import SwiftUI
import UserNotifications

struct TodayView: View {
    @Environment(AppModel.self) private var model
    @State private var notificationStatus: UNAuthorizationStatus = .authorized

    var body: some View {
        let today = model.todaysPhrases()
        let due = model.progress.dueCount(among: model.allPhrases)

        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: Theme.Spacing.xl) {
                    header

                    if notificationStatus == .notDetermined || notificationStatus == .denied {
                        notificationPrompt
                    }

                    VStack(alignment: .leading, spacing: Theme.Spacing.m) {
                        SectionTitle(text: "今日表達")
                        if today.isEmpty {
                            EmptyStateView(symbol: "checkmark.seal", title: "今天都練完了", message: "按＋收一句新的，或去 Library 挑幾句。")
                        }
                        ForEach(today) { phrase in
                            NavigationLink(value: phrase) { TodayPhraseCard(phrase: phrase, isDue: model.progress.states[phrase.id] != nil) }
                                .buttonStyle(.plain)
                        }
                    }

                    VStack(alignment: .leading, spacing: Theme.Spacing.m) {
                        SectionTitle(text: "今天的待辦")
                        NavigationLink {
                            FlashcardSessionView(deck: model.studyDeck())
                        } label: {
                            TodoRow(symbol: "rectangle.on.rectangle.angled", title: "Flash cards",
                                    detail: due > 0 ? "\(due) 張到期複習" : "練今天的新表達")
                        }
                        .buttonStyle(.plain)
                        NavigationLink {
                            GeminiBriefView()
                        } label: {
                            TodoRow(symbol: "bubble.left.and.text.bubble.right", title: "Small talk 練習簡報",
                                    detail: "產生指令，貼到 Gemini 練對話")
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(Theme.Spacing.l)
            }
            .screenBackground()
            .navigationDestination(for: Phrase.self) { PhraseDetailView(phrase: $0) }
            .task { notificationStatus = await model.notifications.authorizationStatus() }
        }
    }

    private var header: some View {
        HStack(alignment: .firstTextBaseline) {
            VStack(alignment: .leading, spacing: 4) {
                Eyebrow(text: Date.now.formatted(.dateTime.weekday(.wide).month().day()))
                Text("Today").font(Theme.Fonts.display(40)).foregroundStyle(Theme.Colors.textPrimary)
            }
            Spacer()
            HStack(spacing: 4) {
                Image(systemName: "flame.fill").foregroundStyle(Theme.Colors.salmon)
                Text("\(model.progress.currentStreak())")
                    .font(.system(size: 20, weight: .bold, design: .serif))
                    .foregroundStyle(Theme.Colors.textPrimary)
            }
            .padding(.horizontal, 12).padding(.vertical, 6)
            .background(Capsule().fill(Theme.Colors.card))
            .accessibilityLabel("連續 \(model.progress.currentStreak()) 天")
        }
    }

    private var notificationPrompt: some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.m) {
            Text("開啟定時通知").font(Theme.Fonts.headline).foregroundStyle(Theme.Colors.textPrimary)
            Text("每天 5 則表達，上班時段推專業、其他時段推日常。")
                .font(Theme.Fonts.body).foregroundStyle(Theme.Colors.textSecondary)
            if notificationStatus == .denied {
                Text("通知已被關閉，請到「設定」重新開啟。")
                    .font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.salmon)
            } else {
                Button("開啟") {
                    Task {
                        await model.notifications.requestAuthorization()
                        notificationStatus = await model.notifications.authorizationStatus()
                        await model.rescheduleNotifications()
                    }
                }
                .buttonStyle(.chunky)
            }
        }
        .chunkyCard(fill: Theme.Colors.cardRaised)
    }
}

struct TodayPhraseCard: View {
    let phrase: Phrase
    let isDue: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.s) {
            HStack {
                TrackChip(track: phrase.track)
                Spacer()
                Eyebrow(text: isDue ? "Review" : "New", color: isDue ? Theme.Colors.salmon : Theme.Colors.teal)
            }
            Text(phrase.text)
                .font(.system(size: 21, weight: .semibold, design: .serif))
                .foregroundStyle(Theme.Colors.textPrimary)
                .multilineTextAlignment(.leading)
            Text("\(phrase.usageZh)｜\(phrase.meaningZh)")
                .font(Theme.Fonts.caption)
                .foregroundStyle(Theme.Colors.textSecondary)
                .multilineTextAlignment(.leading)
        }
        .chunkyCard()
    }
}

struct TodoRow: View {
    let symbol: String
    let title: String
    let detail: String

    var body: some View {
        HStack(spacing: Theme.Spacing.m) {
            Image(systemName: symbol)
                .font(.system(size: 22))
                .foregroundStyle(Theme.Colors.teal)
                .frame(width: 36)
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(Theme.Fonts.headline).foregroundStyle(Theme.Colors.textPrimary)
                Text(detail).font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
            }
            Spacer()
            Image(systemName: "chevron.right").foregroundStyle(Theme.Colors.textSecondary)
        }
        .chunkyCard()
    }
}
