import SwiftUI
import UIKit

struct PhraseRow: View {
    @Environment(AppModel.self) private var model
    let phrase: Phrase

    var body: some View {
        HStack(alignment: .top, spacing: Theme.Spacing.m) {
            VStack(alignment: .leading, spacing: 6) {
                Text(phrase.text)
                    .font(.system(size: 17, weight: .semibold, design: .serif))
                    .foregroundStyle(Theme.Colors.textPrimary)
                    .multilineTextAlignment(.leading)
                Text(phrase.meaningZh)
                    .font(Theme.Fonts.caption)
                    .foregroundStyle(Theme.Colors.textSecondary)
                    .lineLimit(2)
            }
            Spacer(minLength: 0)
            if model.progress.isFavorite(phrase.id) {
                Image(systemName: "heart.fill").foregroundStyle(Theme.Colors.salmon)
            }
        }
        .chunkyCard(padding: Theme.Spacing.m + 2)
    }
}

struct PhraseDetailView: View {
    @Environment(AppModel.self) private var model
    let phrase: Phrase
    @State private var lookupTerm: LookupTerm?

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: Theme.Spacing.xl) {
                header
                meaningCard
                if !phrase.dialogue.isEmpty { dialogueCard }
                if let example = phrase.example { exampleCard(example) }
                reviewInfo
            }
            .padding(Theme.Spacing.l)
        }
        .screenBackground()
        .navigationBarTitleDisplayMode(.inline)
        .sheet(item: $lookupTerm) { term in
            DictionarySheet(term: term.value)
                .presentationDetents([.medium, .large])
        }
    }

    private var header: some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.m) {
            HStack {
                TrackChip(track: phrase.track)
                Eyebrow(text: phrase.function.titleZh)
                Spacer()
            }
            TappableWords(text: phrase.text) { lookupTerm = LookupTerm(value: $0) }
            HStack(spacing: Theme.Spacing.m) {
                IconCircleButton(systemName: "speaker.wave.2.fill", label: "朗讀") { model.speak(phrase.text) }
                IconCircleButton(
                    systemName: model.progress.isFavorite(phrase.id) ? "heart.fill" : "heart",
                    tint: Theme.Colors.salmon, label: "收藏"
                ) { model.progress.toggleFavorite(phrase.id) }
                if phrase.keyChunk != nil || phrase.text.contains(" ") {
                    Button("查整句") { lookupTerm = LookupTerm(value: phrase.keyChunk ?? phrase.text) }
                        .font(Theme.Fonts.caption)
                        .foregroundStyle(Theme.Colors.teal)
                }
                Spacer()
            }
            Text("點任一個字查字典")
                .font(.system(size: 12))
                .foregroundStyle(Theme.Colors.textSecondary)
        }
    }

    private var meaningCard: some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.m) {
            labeled("中文意思", phrase.meaningZh)
            labeled("使用時機", phrase.usageZh)
            if !phrase.isUserCreated { labeled("情境", phrase.situation) }
        }
        .chunkyCard()
    }

    private var dialogueCard: some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.s) {
            Eyebrow(text: "Mini dialogue")
            ForEach(Array(phrase.dialogue.enumerated()), id: \.offset) { index, line in
                Button { model.speak(line.line) } label: {
                    HStack(alignment: .top, spacing: Theme.Spacing.s) {
                        Text(line.speaker)
                            .font(.system(size: 13, weight: .bold))
                            .foregroundStyle(Theme.Colors.textOnLight)
                            .frame(width: 26, height: 26)
                            .background(Circle().fill(index.isMultiple(of: 2) ? Theme.Colors.teal : Theme.Colors.salmon))
                        Text(line.line)
                            .font(Theme.Fonts.body)
                            .foregroundStyle(Theme.Colors.textPrimary)
                            .multilineTextAlignment(.leading)
                        Spacer(minLength: 0)
                    }
                }
                .buttonStyle(.plain)
            }
        }
        .chunkyCard()
    }

    private func exampleCard(_ example: String) -> some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.s) {
            Eyebrow(text: "Example")
            Text(example).font(Theme.Fonts.body).foregroundStyle(Theme.Colors.textPrimary)
        }
        .chunkyCard()
    }

    @ViewBuilder private var reviewInfo: some View {
        if let state = model.progress.states[phrase.id] {
            Text("下次複習：\(state.due.formatted(.relative(presentation: .named)))　失誤 \(state.lapses) 次")
                .font(Theme.Fonts.caption)
                .foregroundStyle(Theme.Colors.textSecondary)
        } else {
            Text("還沒練過")
                .font(Theme.Fonts.caption)
                .foregroundStyle(Theme.Colors.textSecondary)
        }
    }

    private func labeled(_ title: String, _ value: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Eyebrow(text: title)
            Text(value).font(Theme.Fonts.body).foregroundStyle(Theme.Colors.textPrimary)
        }
    }
}

struct LookupTerm: Identifiable {
    let value: String
    var id: String { value }
}

/// Renders a sentence as individually tappable words.
struct TappableWords: View {
    let text: String
    let onTap: (String) -> Void

    var body: some View {
        FlowLayout(spacing: 7, lineSpacing: 4) {
            ForEach(Array(text.split(separator: " ").enumerated()), id: \.offset) { _, token in
                let word = String(token)
                Button { onTap(word) } label: {
                    Text(word)
                        .font(Theme.Fonts.display(30))
                        .foregroundStyle(Theme.Colors.textPrimary)
                }
                .buttonStyle(.plain)
            }
        }
    }
}

/// Bundled dictionary first; falls back to the system "Look Up" dictionary.
struct DictionarySheet: View {
    @Environment(AppModel.self) private var model
    let term: String
    @State private var showSystem = false

    private var cleaned: String {
        term.trimmingCharacters(in: .punctuationCharacters.union(.whitespaces)).lowercased()
    }

    var body: some View {
        let entries = model.content?.lookup(cleaned) ?? []
        NavigationStack {
            Group {
                if entries.isEmpty || showSystem {
                    SystemDictionaryView(term: cleaned)
                } else {
                    ScrollView {
                        VStack(alignment: .leading, spacing: Theme.Spacing.l) {
                            ForEach(entries, id: \.pos) { entry in entryCard(entry) }
                            Button("看系統字典") { showSystem = true }
                                .font(Theme.Fonts.caption)
                                .foregroundStyle(Theme.Colors.teal)
                        }
                        .padding(Theme.Spacing.l)
                    }
                    .screenBackground()
                }
            }
            .navigationTitle(cleaned)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button { model.speak(cleaned) } label: { Image(systemName: "speaker.wave.2") }
                }
            }
        }
    }

    private func entryCard(_ entry: DictionaryEntry) -> some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.s) {
            HStack {
                Eyebrow(text: entry.pos)
                if let ipa = (model.settings.accent == .british ? entry.ipaUK ?? entry.ipaUS : entry.ipaUS ?? entry.ipaUK) {
                    Text(ipa).font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
                }
            }
            ForEach(Array(entry.senses.enumerated()), id: \.offset) { index, sense in
                VStack(alignment: .leading, spacing: 2) {
                    Text("\(index + 1). \(sense.gloss)").foregroundStyle(Theme.Colors.textPrimary)
                    if let example = sense.example {
                        Text(example).italic().font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
                    }
                }
            }
            if !entry.synonyms.isEmpty {
                Text("同義：" + entry.synonyms.joined(separator: ", "))
                    .font(Theme.Fonts.caption)
                    .foregroundStyle(Theme.Colors.teal)
            }
        }
        .chunkyCard()
    }
}

struct SystemDictionaryView: UIViewControllerRepresentable {
    let term: String

    func makeUIViewController(context: Context) -> UIReferenceLibraryViewController {
        UIReferenceLibraryViewController(term: term)
    }

    func updateUIViewController(_ controller: UIReferenceLibraryViewController, context: Context) {}
}
