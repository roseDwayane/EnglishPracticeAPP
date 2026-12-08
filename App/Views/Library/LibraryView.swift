import SwiftUI

struct LibraryView: View {
    @Environment(AppModel.self) private var model
    @State private var track: Track?
    @State private var function: PhraseFunction?
    @State private var search = ""

    private var filtered: [Phrase] {
        let query = search.trimmingCharacters(in: .whitespaces).lowercased()
        return (model.content?.phrases ?? []).filter { p in
            (track == nil || p.track == track)
                && (function == nil || p.function == function)
                && (query.isEmpty || p.text.lowercased().contains(query) || p.meaningZh.contains(query))
        }
    }

    private var availableFunctions: [PhraseFunction] {
        let used = Set((model.content?.phrases ?? []).filter { track == nil || $0.track == track }.map(\.function))
        return PhraseFunction.allCases.filter(used.contains)
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: Theme.Spacing.l) {
                    Text("Library").font(Theme.Fonts.display(40)).foregroundStyle(Theme.Colors.textPrimary)

                    HStack(spacing: Theme.Spacing.s) {
                        Image(systemName: "magnifyingglass").foregroundStyle(Theme.Colors.textSecondary)
                        TextField("搜尋英文或中文", text: $search)
                            .foregroundStyle(Theme.Colors.textPrimary)
                            .autocorrectionDisabled()
                            .textInputAutocapitalization(.never)
                        if !search.isEmpty {
                            Button { search = "" } label: { Image(systemName: "xmark.circle.fill") }
                                .foregroundStyle(Theme.Colors.textSecondary)
                                .accessibilityLabel("清除搜尋")
                        }
                    }
                    .padding(.horizontal, Theme.Spacing.l)
                    .padding(.vertical, 12)
                    .background(Capsule().fill(Theme.Colors.card))

                    HStack(spacing: Theme.Spacing.m) {
                        NavigationLink {
                            PhraseListView(title: "收藏", phrases: model.allPhrases.filter { model.progress.isFavorite($0.id) },
                                           emptyMessage: "在表達詳情或通知上按「收藏」。")
                        } label: {
                            ShortcutTile(symbol: "heart.fill", tint: Theme.Colors.salmon, title: "收藏",
                                         count: model.progress.favorites.count)
                        }
                        NavigationLink {
                            InboxView()
                        } label: {
                            ShortcutTile(symbol: "tray.and.arrow.down.fill", tint: Theme.Colors.teal, title: "收句匣",
                                         count: model.progress.userPhrases.count)
                        }
                    }
                    .buttonStyle(.plain)

                    trackPicker
                    functionPicker

                    LazyVStack(spacing: Theme.Spacing.m) {
                        ForEach(filtered) { phrase in
                            NavigationLink(value: phrase) { PhraseRow(phrase: phrase) }
                                .buttonStyle(.plain)
                        }
                    }
                    if filtered.isEmpty {
                        EmptyStateView(symbol: "magnifyingglass", title: "找不到", message: "換個軌道或關鍵字試試。")
                    }
                }
                .padding(Theme.Spacing.l)
            }
            .screenBackground()
            .navigationDestination(for: Phrase.self) { PhraseDetailView(phrase: $0) }
        }
    }

    private var trackPicker: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: Theme.Spacing.s) {
                FilterChip(title: "全部", selected: track == nil, tint: Theme.Colors.cream) { track = nil; function = nil }
                ForEach(Track.allCases) { t in
                    FilterChip(title: "\(t.skillZh)·\(t.titleZh)", selected: track == t, tint: Theme.color(for: t)) {
                        track = t
                        function = nil
                    }
                }
            }
        }
    }

    private var functionPicker: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: Theme.Spacing.s) {
                FilterChip(title: "所有功能", selected: function == nil, tint: Theme.Colors.cream) { function = nil }
                ForEach(availableFunctions, id: \.self) { f in
                    FilterChip(title: f.titleZh, selected: function == f, tint: Theme.Colors.cream) { function = f }
                }
            }
        }
    }
}

struct FilterChip: View {
    let title: String
    let selected: Bool
    let tint: Color
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Text(title)
                .font(Theme.Fonts.caption)
                .padding(.horizontal, 12).padding(.vertical, 7)
                .foregroundStyle(selected ? Theme.Colors.textOnLight : Theme.Colors.textPrimary)
                .background(Capsule().fill(selected ? tint : Theme.Colors.card))
                .overlay(Capsule().strokeBorder(Theme.Colors.edge, lineWidth: 1.5))
        }
        .accessibilityAddTraits(selected ? .isSelected : [])
    }
}

struct ShortcutTile: View {
    let symbol: String
    let tint: Color
    let title: String
    let count: Int

    var body: some View {
        HStack(spacing: Theme.Spacing.m) {
            Image(systemName: symbol).font(.system(size: 26)).foregroundStyle(tint)
            VStack(alignment: .leading, spacing: 0) {
                Text(title).font(Theme.Fonts.headline).foregroundStyle(Theme.Colors.textPrimary)
                Text("\(count)").font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
            }
            Spacer(minLength: 0)
        }
        .chunkyCard()
    }
}

struct PhraseListView: View {
    let title: String
    let phrases: [Phrase]
    let emptyMessage: String

    var body: some View {
        ScrollView {
            LazyVStack(spacing: Theme.Spacing.m) {
                if phrases.isEmpty {
                    EmptyStateView(symbol: "tray", title: "還沒有東西", message: emptyMessage)
                }
                ForEach(phrases) { phrase in
                    NavigationLink(value: phrase) { PhraseRow(phrase: phrase) }
                        .buttonStyle(.plain)
                }
            }
            .padding(Theme.Spacing.l)
        }
        .screenBackground()
        .navigationTitle(title)
    }
}

struct InboxView: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        List {
            if model.progress.userPhrases.isEmpty {
                EmptyStateView(symbol: "tray", title: "收句匣是空的", message: "按右下角的＋，把 IG、演講、論文、Email 裡看到的好句子收進來。")
                    .listRowBackground(Color.clear)
            }
            ForEach(model.progress.userPhrases) { phrase in
                NavigationLink(value: phrase) {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(phrase.text).font(.system(size: 17, design: .serif)).foregroundStyle(Theme.Colors.textPrimary)
                        Text("\(phrase.track.titleZh)｜\(phrase.meaningZh)")
                            .font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
                    }
                }
                .listRowBackground(Theme.Colors.card)
            }
            .onDelete { offsets in
                let ids = offsets.map { model.progress.userPhrases[$0].id }
                ids.forEach { model.progress.deleteUserPhrase(id: $0) }
            }
        }
        .scrollContentBackground(.hidden)
        .screenBackground()
        .navigationTitle("收句匣")
    }
}
