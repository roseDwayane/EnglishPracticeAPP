import Foundation

/// The four three-option game types; one engine, different question builders.
enum QuizKind: String, CaseIterable, Codable, Hashable, Identifiable, Sendable {
    case respond   // 對方說了這句，選最自然的回應
    case context   // 這句表達用在哪個情境
    case upgrade   // 選出更漂亮、更自然的說法
    case gap       // 補上句子裡缺的語塊

    var id: String { rawValue }

    var titleZh: String {
        switch self {
        case .respond: return "接話"
        case .context: return "情境配對"
        case .upgrade: return "升級說法"
        case .gap: return "補語塊"
        }
    }

    var instructionZh: String {
        switch self {
        case .respond: return "對方這樣說，你最自然的回應是？"
        case .context: return "這句話用在哪個情境？"
        case .upgrade: return "哪個說法更自然、更漂亮？"
        case .gap: return "補上缺的語塊"
        }
    }
}

struct QuizQuestion: Identifiable, Hashable, Sendable {
    var id: String
    var kind: QuizKind
    var prompt: String
    var options: [String]
    var correctIndex: Int
    /// The expression this question trains (nil for upgrade questions).
    var expressionID: String?
    /// Shown in the feedback panel.
    var answerText: String
    var example: String?

    var correctOption: String { options[correctIndex] }
}

enum QuizEngine {
    static let optionCount = 3
    /// Functions that cannot pass as a natural reply to what someone just said.
    static let notAReply: Set<PhraseFunction> = [.opening, .closing, .transition]

    // MARK: Single questions

    static func question(
        kind: QuizKind,
        for target: Phrase,
        pool: [Phrase],
        using rng: inout some RandomNumberGenerator
    ) -> QuizQuestion? {
        switch kind {
        case .respond: return respond(target, pool: pool, rng: &rng)
        case .context: return context(target, pool: pool, rng: &rng)
        case .gap: return gap(target, pool: pool, rng: &rng)
        case .upgrade: return nil
        }
    }

    static func question(for upgrade: Upgrade, using rng: inout some RandomNumberGenerator) -> QuizQuestion? {
        let distractors = uniqueStrings(upgrade.distractors.filter { normalized($0) != normalized(upgrade.better) })
        guard distractors.count >= optionCount - 1 else { return nil }
        let picked = Array(distractors.shuffled(using: &rng).prefix(optionCount - 1))
        return assemble(
            id: "upgrade-\(upgrade.id)", kind: .upgrade, prompt: upgrade.plain,
            correct: upgrade.better, distractors: picked, expressionID: nil,
            answerText: upgrade.better, example: upgrade.noteZh, rng: &rng
        )
    }

    private static func respond(_ target: Phrase, pool: [Phrase], rng: inout some RandomNumberGenerator) -> QuizQuestion? {
        guard let cue = target.cue, !cue.isEmpty else { return nil }
        // Distractors must be clearly wrong as a reply. Buffers, reactions and follow-up questions
        // answer almost any cue, so only phrases that open, close or switch a conversation qualify,
        // and never ones sharing the target's function.
        let others = pool.filter {
            $0.id != target.id && normalized($0.text) != normalized(target.text)
                && notAReply.contains($0.function) && $0.function != target.function
        }
        let tiers: [[Phrase]] = [
            others.filter { $0.track == target.track },
            others.filter { $0.register == target.register },
            others,
        ]
        guard let distractors = pickDistractors(from: tiers.map { $0.map(\.text) }, excluding: target.text, rng: &rng) else { return nil }
        return assemble(
            id: "respond-\(target.id)", kind: .respond, prompt: cue,
            correct: target.text, distractors: distractors, expressionID: target.id,
            answerText: target.text, example: target.example, rng: &rng
        )
    }

    private static func context(_ target: Phrase, pool: [Phrase], rng: inout some RandomNumberGenerator) -> QuizQuestion? {
        guard !target.usageZh.isEmpty else { return nil }
        let others = pool.filter { $0.id != target.id && $0.function != target.function }
        let tiers: [[String]] = [
            others.filter { $0.track == target.track }.map(\.usageZh),
            others.map(\.usageZh),
        ]
        guard let distractors = pickDistractors(from: tiers, excluding: target.usageZh, rng: &rng) else { return nil }
        return assemble(
            id: "context-\(target.id)", kind: .context, prompt: target.text,
            correct: target.usageZh, distractors: distractors, expressionID: target.id,
            answerText: target.text, example: target.example, rng: &rng
        )
    }

    private static func gap(_ target: Phrase, pool: [Phrase], rng: inout some RandomNumberGenerator) -> QuizQuestion? {
        guard let chunk = target.keyChunk, !chunk.isEmpty,
              let range = target.text.range(of: chunk) else { return nil }
        let blanked = target.text.replacingCharacters(in: range, with: "____")
        let others = pool.filter { $0.id != target.id }
        let tiers: [[String]] = [
            others.filter { $0.track == target.track }.compactMap(\.keyChunk),
            others.compactMap(\.keyChunk),
        ]
        guard let distractors = pickDistractors(from: tiers, excluding: chunk, rng: &rng) else { return nil }
        return assemble(
            id: "gap-\(target.id)", kind: .gap, prompt: blanked,
            correct: chunk, distractors: distractors, expressionID: target.id,
            answerText: target.text, example: target.example, rng: &rng
        )
    }

    // MARK: Sessions

    /// Builds up to `count` questions. Targets are tried in order; question kinds
    /// rotate through `kinds`, skipping a kind a target lacks material for.
    /// Upgrade questions are interleaved when `.upgrade` is among the kinds.
    static func session(
        kinds: [QuizKind],
        targets: [Phrase],
        pool: [Phrase],
        upgrades: [Upgrade],
        count: Int,
        using rng: inout some RandomNumberGenerator
    ) -> [QuizQuestion] {
        guard !kinds.isEmpty, count > 0 else { return [] }
        var questions: [QuizQuestion] = []
        var upgradeQueue = upgrades.shuffled(using: &rng)[...]
        var targetQueue = targets[...]
        var turn = 0
        var stalled = 0

        while questions.count < count, stalled < kinds.count {
            let kind = kinds[turn % kinds.count]
            turn += 1
            var made: QuizQuestion?

            if kind == .upgrade {
                while made == nil, let next = upgradeQueue.popFirst() {
                    made = question(for: next, using: &rng)
                }
            } else {
                // Try the next target that has material for this kind.
                var skipped: [Phrase] = []
                while made == nil, let next = targetQueue.popFirst() {
                    if let q = question(kind: kind, for: next, pool: pool, using: &rng) {
                        made = q
                    } else {
                        skipped.append(next)
                    }
                }
                // Give skipped targets a chance with other kinds.
                targetQueue = (skipped + Array(targetQueue))[...]
            }

            if let made {
                questions.append(made)
                stalled = 0
            } else {
                stalled += 1
            }
        }
        return questions
    }

    // MARK: Helpers

    private static func pickDistractors(
        from tiers: [[String]],
        excluding correct: String,
        rng: inout some RandomNumberGenerator
    ) -> [String]? {
        var chosen: [String] = []
        var seen: Set<String> = [normalized(correct)]
        for tier in tiers {
            for candidate in uniqueStrings(tier).shuffled(using: &rng) where chosen.count < optionCount - 1 {
                let key = normalized(candidate)
                guard !key.isEmpty, !seen.contains(key) else { continue }
                seen.insert(key)
                chosen.append(candidate)
            }
            if chosen.count == optionCount - 1 { return chosen }
        }
        return nil
    }

    private static func assemble(
        id: String, kind: QuizKind, prompt: String, correct: String, distractors: [String],
        expressionID: String?, answerText: String, example: String?,
        rng: inout some RandomNumberGenerator
    ) -> QuizQuestion {
        var options = distractors
        let correctIndex = Int.random(in: 0...options.count, using: &rng)
        options.insert(correct, at: correctIndex)
        return QuizQuestion(
            id: id, kind: kind, prompt: prompt, options: options, correctIndex: correctIndex,
            expressionID: expressionID, answerText: answerText, example: example
        )
    }

    private static func uniqueStrings(_ values: [String]) -> [String] {
        var seen = Set<String>()
        return values.filter { seen.insert(normalized($0)).inserted }
    }

    static func normalized(_ s: String) -> String {
        s.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
    }
}

/// Deterministic generator for tests and reproducible sessions (SplitMix64).
struct SeededGenerator: RandomNumberGenerator {
    private var state: UInt64
    init(seed: UInt64) { state = seed }
    mutating func next() -> UInt64 {
        state &+= 0x9E37_79B9_7F4A_7C15
        var z = state
        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
        return z ^ (z >> 31)
    }
}
