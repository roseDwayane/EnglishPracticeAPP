import SwiftUI

struct PracticeView: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: Theme.Spacing.l) {
                    Text("Practice").font(Theme.Fonts.display(40)).foregroundStyle(Theme.Colors.textPrimary)

                    NavigationLink {
                        FlashcardSessionView(deck: model.studyDeck())
                    } label: {
                        GameTile(eyebrow: "Review", title: "Flash cards",
                                 subtitle: "正面看情境，想出那句話；右滑會、左滑不會", tint: Theme.Colors.cream)
                    }
                    .buttonStyle(.plain)

                    SectionTitle(text: "三選一")
                    ForEach(QuizKind.allCases) { kind in
                        NavigationLink {
                            QuizSessionView(kinds: [kind])
                        } label: {
                            GameTile(eyebrow: kind.rawValue, title: kind.titleZh, subtitle: kind.instructionZh,
                                     tint: tint(for: kind))
                        }
                        .buttonStyle(.plain)
                    }

                    NavigationLink {
                        QuizSessionView(kinds: QuizKind.allCases)
                    } label: {
                        GameTile(eyebrow: "Mix", title: "四種混合", subtitle: "每種題型輪流出", tint: Theme.Colors.teal)
                    }
                    .buttonStyle(.plain)

                    Text("Sprint、Game shuffle、排句子在第二版。")
                        .font(Theme.Fonts.caption)
                        .foregroundStyle(Theme.Colors.textSecondary)
                }
                .padding(Theme.Spacing.l)
            }
            .screenBackground()
        }
    }

    private func tint(for kind: QuizKind) -> Color {
        switch kind {
        case .respond: return Theme.Colors.teal
        case .context: return Theme.Colors.salmon
        case .upgrade: return Theme.Colors.green
        case .gap: return Theme.Colors.cream
        }
    }
}

struct GameTile: View {
    let eyebrow: String
    let title: String
    let subtitle: String
    let tint: Color

    var body: some View {
        HStack(spacing: Theme.Spacing.l) {
            RoundedRectangle(cornerRadius: 12, style: .continuous)
                .fill(tint)
                .frame(width: 10)
            VStack(alignment: .leading, spacing: 4) {
                Eyebrow(text: eyebrow)
                Text(title).font(Theme.Fonts.title).foregroundStyle(Theme.Colors.textPrimary)
                Text(subtitle).font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
                    .multilineTextAlignment(.leading)
            }
            Spacer(minLength: 0)
        }
        .fixedSize(horizontal: false, vertical: true)
        .chunkyCard()
    }
}

// MARK: - Flash cards

struct FlashcardSessionView: View {
    @Environment(AppModel.self) private var model
    @Environment(\.dismiss) private var dismiss
    let deck: [Phrase]
    @State private var session: FlashcardSession?
    @State private var drag: CGSize = .zero

    var body: some View {
        ScrollView {
        VStack(spacing: Theme.Spacing.l) {
            if let session {
                if session.isFinished {
                    SessionSummary(title: "這疊練完了",
                                   lines: ["會：\(session.known)", "不會：\(session.unknown)（今天稍後會再出現）"]) { dismiss() }
                } else if let card = session.current {
                    Eyebrow(text: "\(session.index + 1) / \(session.deck.count)")
                        .accessibilityIdentifier("flashcardCounter")
                    cardView(card, flipped: session.isFlipped)
                        .offset(x: drag.width, y: drag.height * 0.2)
                        .rotationEffect(.degrees(Double(drag.width) / 20))
                        .gesture(
                            DragGesture()
                                .onChanged { if session.isFlipped { drag = $0.translation } }
                                .onEnded { value in
                                    defer { withAnimation(.spring) { drag = .zero } }
                                    guard session.isFlipped else { return }
                                    if value.translation.width > 110 { session.grade(.good) }
                                    else if value.translation.width < -110 { session.grade(.again) }
                                }
                        )
                        .onTapGesture { withAnimation(.easeInOut(duration: 0.25)) { session.isFlipped.toggle() } }
                    if session.isFlipped {
                        HStack(spacing: Theme.Spacing.m) {
                            Button("不會") { session.grade(.again) }.buttonStyle(.chunky(Theme.Colors.salmon))
                            Button("會") { session.grade(.good) }.buttonStyle(.chunky(Theme.Colors.green))
                        }
                    } else {
                        Button("翻面") { withAnimation { session.isFlipped = true } }.buttonStyle(.chunky)
                    }
                }
            }
        }
        .padding(Theme.Spacing.l)
        }
        .scrollBounceBehavior(.basedOnSize)
        .screenBackground()
        .navigationTitle("Flash cards")
        .navigationBarTitleDisplayMode(.inline)
        .onAppear {
            if session == nil {
                session = FlashcardSession(deck: deck) { id, grade in model.progress.record(phraseID: id, grade: grade) }
            }
        }
    }

    @ViewBuilder
    private func cardView(_ card: Phrase, flipped: Bool) -> some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.l) {
            TrackChip(track: card.track)
            if flipped {
                Text(card.text)
                    .font(Theme.Fonts.display(28))
                    .foregroundStyle(Theme.Colors.textPrimary)
                Text(card.meaningZh).font(Theme.Fonts.body).foregroundStyle(Theme.Colors.teal)
                ForEach(Array(card.dialogue.enumerated()), id: \.offset) { _, line in
                    Text("\(line.speaker): \(line.line)")
                        .font(Theme.Fonts.caption)
                        .foregroundStyle(Theme.Colors.textSecondary)
                }
                Button { model.speak(card.text) } label: { Label("朗讀", systemImage: "speaker.wave.2.fill") }
                    .foregroundStyle(Theme.Colors.teal)
            } else {
                Eyebrow(text: "Situation")
                Text(card.situation)
                    .font(.system(size: 22, weight: .medium, design: .serif))
                    .foregroundStyle(Theme.Colors.textPrimary)
                Text(card.usageZh).font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
                Text("你會怎麼說？點卡片翻面").font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
            }
            Spacer(minLength: 0)
        }
        .frame(maxWidth: .infinity, minHeight: 340, alignment: .topLeading)
        .chunkyCard(fill: flipped ? Theme.Colors.cardRaised : Theme.Colors.card)
        .overlay(alignment: .topTrailing) {
            if drag.width > 40 { swipeBadge("會", Theme.Colors.green) }
            else if drag.width < -40 { swipeBadge("不會", Theme.Colors.salmon) }
        }
    }

    private func swipeBadge(_ text: String, _ color: Color) -> some View {
        Text(text)
            .font(.system(size: 16, weight: .bold))
            .foregroundStyle(Theme.Colors.textOnLight)
            .padding(.horizontal, 14).padding(.vertical, 6)
            .background(Capsule().fill(color))
            .padding(Theme.Spacing.l)
    }
}

// MARK: - Three-option game

struct QuizSessionView: View {
    @Environment(AppModel.self) private var model
    @Environment(\.dismiss) private var dismiss
    let kinds: [QuizKind]
    @State private var session: QuizSession?

    var body: some View {
        // ZStack with a non-empty layer: an empty Group would never fire onAppear, so no session would start.
        ZStack(alignment: .top) {
            Color.clear
            if let session {
                switch session.phase {
                case .finished:
                    SessionSummary(
                        title: session.questions.isEmpty ? "素材不夠出題" : "完成！",
                        lines: session.questions.isEmpty
                            ? ["這個題型目前沒有足夠的句子。"]
                            : ["答對 \(session.correctCount) / \(session.questions.count)",
                               session.missed.isEmpty ? "全對！" : "答錯的已排回複習"]
                    ) { dismiss() }
                    .padding(Theme.Spacing.l)
                case .answering, .feedback:
                    // Scrollable: prompt + three options + feedback panel can outgrow the screen.
                    ScrollViewReader { proxy in
                        ScrollView {
                            VStack(alignment: .leading, spacing: Theme.Spacing.l) {
                                if let question = session.current { questionView(question, session: session) }
                                Color.clear.frame(height: 1).id("bottom")
                            }
                            .padding(Theme.Spacing.l)
                        }
                        .onChange(of: session.phase) { _, phase in
                            if case .feedback = phase { withAnimation { proxy.scrollTo("bottom", anchor: .bottom) } }
                        }
                    }
                }
            }
        }
        .frame(maxHeight: .infinity, alignment: .top)
        .screenBackground()
        .navigationTitle(kinds.count == 1 ? kinds[0].titleZh : "混合")
        .navigationBarTitleDisplayMode(.inline)
        .onAppear { if session == nil { session = makeSession() } }
    }

    private func makeSession() -> QuizSession {
        var rng = SystemRandomNumberGenerator()
        let pool = model.content?.phrases ?? []
        let targets = model.studyDeck(limit: 40).filter { !$0.isUserCreated } + pool.shuffled(using: &rng)
        var seen = Set<String>()
        let uniqueTargets = targets.filter { seen.insert($0.id).inserted }
        let questions = QuizEngine.session(kinds: kinds, targets: uniqueTargets, pool: pool,
                                           upgrades: model.content?.upgrades ?? [], count: 10, using: &rng)
        return QuizSession(questions: questions) { id, grade in model.progress.record(phraseID: id, grade: grade) }
    }

    @ViewBuilder
    private func questionView(_ question: QuizQuestion, session: QuizSession) -> some View {
        ProgressView(value: session.progress).tint(Theme.Colors.teal)
        Eyebrow(text: "\(question.kind.titleZh) · \(session.index + 1) / \(session.questions.count)")
        Text(question.kind.instructionZh).font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
        Text(question.prompt)
            .font(Theme.Fonts.display(question.prompt.count > 60 ? 22 : 26))
            .foregroundStyle(Theme.Colors.textPrimary)
            .fixedSize(horizontal: false, vertical: true)

        VStack(spacing: Theme.Spacing.m) {
            ForEach(Array(question.options.enumerated()), id: \.offset) { index, option in
                Button { session.choose(index) } label: {
                    Text(option)
                        .font(.system(size: 17, weight: .medium))
                        .multilineTextAlignment(.leading)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
                .buttonStyle(OptionButtonStyle(state: optionState(index, question: question, phase: session.phase)))
                .disabled(session.phase != .answering)
                .accessibilityIdentifier("quizOption\(index)")
            }
        }

        if case let .feedback(chosen) = session.phase {
            FeedbackPanel(question: question, correct: chosen == question.correctIndex) { model.speak(question.answerText) }
            Button(session.index + 1 < session.questions.count ? "下一題" : "看結果") { session.next() }
                .buttonStyle(.chunky)
                .accessibilityIdentifier("quizNext")
        }
    }

    private func optionState(_ index: Int, question: QuizQuestion, phase: QuizSession.Phase) -> OptionButtonStyle.State {
        guard case let .feedback(chosen) = phase else { return .idle }
        if index == question.correctIndex { return .correct }
        if index == chosen { return .wrong }
        return .dimmed
    }
}

struct OptionButtonStyle: ButtonStyle {
    enum State { case idle, correct, wrong, dimmed }
    let state: State

    func makeBody(configuration: Configuration) -> some View {
        let fill: Color = switch state {
        case .idle: Theme.Colors.card
        case .correct: Theme.Colors.green
        case .wrong: Theme.Colors.salmon
        case .dimmed: Theme.Colors.card.opacity(0.5)
        }
        let foreground = (state == .correct || state == .wrong) ? Theme.Colors.textOnLight : Theme.Colors.textPrimary
        configuration.label
            .foregroundStyle(foreground)
            .chunkyCard(fill: configuration.isPressed ? Theme.Colors.cardRaised : fill, radius: 18, padding: Theme.Spacing.l)
    }
}

struct FeedbackPanel: View {
    let question: QuizQuestion
    let correct: Bool
    let speak: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.s) {
            Eyebrow(text: correct ? "Correct" : "Not quite", color: correct ? Theme.Colors.green : Theme.Colors.salmon)
            HStack(alignment: .top) {
                Text(question.answerText)
                    .font(.system(size: 19, weight: .semibold, design: .serif))
                    .foregroundStyle(Theme.Colors.textPrimary)
                Spacer()
                IconCircleButton(systemName: "speaker.wave.2.fill", label: "朗讀", action: speak)
            }
            if let example = question.example, !example.isEmpty {
                Text(example).font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
            }
        }
        .chunkyCard(fill: Theme.Colors.cardRaised)
    }
}

struct SessionSummary: View {
    let title: String
    let lines: [String]
    let done: () -> Void

    var body: some View {
        VStack(spacing: Theme.Spacing.l) {
            Spacer()
            Text(title).font(Theme.Fonts.display(32)).foregroundStyle(Theme.Colors.textPrimary)
            ForEach(lines, id: \.self) { Text($0).font(Theme.Fonts.body).foregroundStyle(Theme.Colors.textSecondary) }
            Spacer()
            Button("完成", action: done).buttonStyle(.chunky)
        }
        .frame(maxWidth: .infinity, minHeight: 420)
    }
}
