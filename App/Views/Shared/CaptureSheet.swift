import SwiftUI
import UIKit

/// The global "+" inbox: paste or type a sentence you heard or read; it joins today's reviews.
struct CaptureSheet: View {
    @Environment(AppModel.self) private var model
    @Environment(\.dismiss) private var dismiss
    @State private var text = ""
    @State private var meaning = ""
    @State private var note = ""
    @State private var track: Track = .igListening
    @State private var saved: Phrase?
    @FocusState private var focused: Bool

    private var canSave: Bool { !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: Theme.Spacing.l) {
                    Text("記下你聽到或讀到的那句")
                        .font(Theme.Fonts.display(26))
                        .foregroundStyle(Theme.Colors.textPrimary)

                    VStack(alignment: .leading, spacing: Theme.Spacing.s) {
                        Eyebrow(text: "Sentence")
                        TextField("e.g. I'm gonna be honest with you", text: $text, axis: .vertical)
                            .lineLimit(2...5)
                            .focused($focused)
                            .font(.system(size: 18, design: .serif))
                            .foregroundStyle(Theme.Colors.textPrimary)
                        if UIPasteboard.general.hasStrings {
                            Button {
                                text = UIPasteboard.general.string ?? text
                            } label: {
                                Label("貼上剪貼簿", systemImage: "doc.on.clipboard")
                            }
                            .font(Theme.Fonts.caption)
                            .foregroundStyle(Theme.Colors.teal)
                        }
                    }
                    .chunkyCard()

                    VStack(alignment: .leading, spacing: Theme.Spacing.s) {
                        Eyebrow(text: "Track")
                        ScrollView(.horizontal, showsIndicators: false) {
                            HStack {
                                ForEach(Track.allCases) { t in
                                    Button { track = t } label: {
                                        Text(t.titleZh)
                                            .font(Theme.Fonts.caption)
                                            .padding(.horizontal, 12).padding(.vertical, 7)
                                            .foregroundStyle(track == t ? Theme.Colors.textOnLight : Theme.Colors.textPrimary)
                                            .background(Capsule().fill(track == t ? Theme.color(for: t) : Theme.Colors.cardRaised))
                                    }
                                }
                            }
                        }
                        TextField("中文意思（可之後再補）", text: $meaning)
                            .foregroundStyle(Theme.Colors.textPrimary)
                        TextField("在哪裡聽到／什麼時候用（選填）", text: $note)
                            .foregroundStyle(Theme.Colors.textPrimary)
                    }
                    .chunkyCard()

                    Button("收進句庫") { save() }
                        .buttonStyle(.chunky)
                        .disabled(!canSave)
                        .opacity(canSave ? 1 : 0.5)

                    Text("收進來的句子今天就會出現在 Flash cards，之後也會出現在通知裡。")
                        .font(Theme.Fonts.caption)
                        .foregroundStyle(Theme.Colors.textSecondary)
                }
                .padding(Theme.Spacing.l)
            }
            .screenBackground()
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("取消") { dismiss() } }
            }
            .navigationDestination(item: $saved) { phrase in
                PhraseDetailView(phrase: phrase)
            }
            .onAppear { focused = true }
        }
    }

    private func save() {
        saved = model.progress.addUserPhrase(text: text, track: track, meaningZh: meaning, note: note)
        text = ""
        meaning = ""
        note = ""
    }
}

/// Copy-paste prompt for practising small talk in the Gemini app.
struct GeminiBriefView: View {
    @Environment(AppModel.self) private var model
    @State private var sceneIndex = 0
    @State private var copied = false

    private var phrases: [Phrase] {
        let today = model.todaysPhrases().filter { $0.track == .smallTalk }
        if today.count >= 3 { return Array(today.prefix(5)) }
        let pool = model.allPhrases.filter { $0.track == .smallTalk }
        return Array((today + pool.filter { p in !today.contains(p) }).prefix(5))
    }

    private var brief: String {
        GeminiBriefBuilder.smallTalk(expressions: phrases, scene: GeminiBriefBuilder.smallTalkScenes[sceneIndex])
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: Theme.Spacing.l) {
                Text("Small talk 練習簡報")
                    .font(Theme.Fonts.display(26))
                    .foregroundStyle(Theme.Colors.textPrimary)
                Text("複製下面的指令，貼到 Gemini 開始對話。練完回來把卡住的句子標成「不會」。")
                    .font(Theme.Fonts.body)
                    .foregroundStyle(Theme.Colors.textSecondary)

                Picker("場合", selection: $sceneIndex) {
                    Text("實驗室").tag(0)
                    Text("研討會").tag(1)
                    Text("聚會").tag(2)
                }
                .pickerStyle(.segmented)

                Text(brief)
                    .font(.system(size: 14, design: .monospaced))
                    .foregroundStyle(Theme.Colors.textPrimary)
                    .textSelection(.enabled)
                    .chunkyCard(fill: Theme.Colors.canvasDeep)

                Button(copied ? "已複製" : "複製指令") {
                    UIPasteboard.general.string = brief
                    copied = true
                }
                .buttonStyle(.chunky)

                ShareLink(item: brief) {
                    Label("分享到其他 app", systemImage: "square.and.arrow.up")
                }
                .foregroundStyle(Theme.Colors.teal)
            }
            .padding(Theme.Spacing.l)
        }
        .screenBackground()
        .onChange(of: sceneIndex) { copied = false }
    }
}
