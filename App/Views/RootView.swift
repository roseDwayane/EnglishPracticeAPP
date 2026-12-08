import SwiftUI

enum AppTab: String, CaseIterable, Identifiable {
    case today, library, journey, practice, profile

    var id: String { rawValue }

    var title: String {
        switch self {
        case .today: return "Today"
        case .library: return "Library"
        case .journey: return "Journey"
        case .practice: return "Practice"
        case .profile: return "Profile"
        }
    }

    var symbol: String {
        switch self {
        case .today: return "sun.max"
        case .library: return "square.grid.2x2"
        case .journey: return "map"
        case .practice: return "graduationcap"
        case .profile: return "person"
        }
    }
}

struct RootView: View {
    @Environment(AppModel.self) private var model
    // `-initialTab library` as a launch argument opens another tab (used for simulator screenshots).
    @State private var tab: AppTab = AppTab(rawValue: UserDefaults.standard.string(forKey: "initialTab") ?? "") ?? .today
    @State private var showCapture = false

    var body: some View {
        @Bindable var model = model
        ZStack(alignment: .bottom) {
            Group {
                if let error = model.contentError {
                    EmptyStateView(symbol: "exclamationmark.triangle", title: "內容庫讀取失敗", message: error)
                        .frame(maxHeight: .infinity)
                        .screenBackground()
                } else {
                    content
                }
            }
            .safeAreaInset(edge: .bottom) { Color.clear.frame(height: 76) }

            HStack(alignment: .bottom, spacing: Theme.Spacing.s) {
                FloatingTabBar(selection: $tab)
                CaptureButton { showCapture = true }
            }
            .padding(.horizontal, Theme.Spacing.m)
            .padding(.bottom, Theme.Spacing.xs)
        }
        .sheet(isPresented: $showCapture) {
            CaptureSheet()
        }
        .sheet(item: Binding(
            get: { model.pendingPhraseID.flatMap { model.phrase(id: $0) } },
            set: { if $0 == nil { model.pendingPhraseID = nil } }
        )) { phrase in
            NavigationStack { PhraseDetailView(phrase: phrase) }
        }
    }

    @ViewBuilder private var content: some View {
        switch tab {
        case .today: TodayView()
        case .library: LibraryView()
        case .journey: JourneyView()
        case .practice: PracticeView()
        case .profile: ProfileView()
        }
    }
}

struct FloatingTabBar: View {
    @Binding var selection: AppTab

    var body: some View {
        HStack(spacing: 0) {
            ForEach(AppTab.allCases) { tab in
                Button {
                    selection = tab
                } label: {
                    VStack(spacing: 3) {
                        Image(systemName: tab.symbol).font(.system(size: 19, weight: .medium))
                        Text(tab.title).font(.system(size: 10, weight: .medium))
                    }
                    .foregroundStyle(selection == tab ? Theme.Colors.textPrimary : Theme.Colors.textSecondary)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 8)
                    .background {
                        if selection == tab {
                            Capsule().fill(Theme.Colors.canvasDeep)
                        }
                    }
                }
                .accessibilityLabel(tab.title)
                .accessibilityAddTraits(selection == tab ? .isSelected : [])
            }
        }
        .padding(5)
        .background(.ultraThinMaterial, in: Capsule())
        .overlay(Capsule().strokeBorder(Color.white.opacity(0.12), lineWidth: 1))
    }
}

struct CaptureButton: View {
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Image(systemName: "plus")
                .font(.system(size: 22, weight: .bold))
                .foregroundStyle(Theme.Colors.textOnLight)
                .frame(width: 58, height: 58)
                .background(Circle().fill(Theme.Colors.salmon))
                .overlay(Circle().strokeBorder(Theme.Colors.edge, lineWidth: 2))
        }
        .accessibilityLabel("收句")
    }
}
