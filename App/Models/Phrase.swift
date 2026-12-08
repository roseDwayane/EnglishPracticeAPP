import Foundation

// Domain layer: Foundation only (enforced by Scripts/dependency_rules.sh).

/// The six practice tracks. Raw values are the identifiers used in content seeds and SQLite.
enum Track: String, CaseIterable, Codable, Hashable, Identifiable, Sendable {
    case igListening
    case speech
    case smallTalk
    case meeting
    case paper
    case email

    var id: String { rawValue }

    var titleZh: String {
        switch self {
        case .igListening: return "Instagram"
        case .speech: return "Speech"
        case .smallTalk: return "Small talk"
        case .meeting: return "Meeting"
        case .paper: return "Paper"
        case .email: return "Email"
        }
    }

    var skillZh: String {
        switch self {
        case .igListening, .speech: return "聽"
        case .smallTalk, .meeting: return "說"
        case .paper: return "讀"
        case .email: return "寫"
        }
    }

    /// The register most of this track's phrases belong to.
    var defaultRegister: Register {
        switch self {
        case .igListening, .smallTalk: return .casual
        case .speech, .meeting, .paper, .email: return .professional
        }
    }

    /// SF Symbol name; kept as a plain string so the domain layer stays UI-free.
    var symbolName: String {
        switch self {
        case .igListening: return "play.rectangle"
        case .speech: return "mic"
        case .smallTalk: return "bubble.left.and.bubble.right"
        case .meeting: return "person.3"
        case .paper: return "doc.text"
        case .email: return "envelope"
        }
    }
}

enum Register: String, CaseIterable, Codable, Hashable, Sendable {
    case casual
    case professional

    var titleZh: String { self == .casual ? "日常" : "專業" }
}

/// What a phrase does in a conversation or text.
enum PhraseFunction: String, CaseIterable, Codable, Hashable, Sendable {
    case opening, responding, extending, transition, emphasis, buffer, request, closing
    case hedging, contrast, gap, reporting, reaction, connectedSpeech, summarizing
    case followUp, thanks, scheduling

    var titleZh: String {
        switch self {
        case .opening: return "開場"
        case .responding: return "接話"
        case .extending: return "延伸提問"
        case .transition: return "轉折"
        case .emphasis: return "強調"
        case .buffer: return "緩衝"
        case .request: return "請求"
        case .closing: return "收尾"
        case .hedging: return "謹慎下結論"
        case .contrast: return "對比"
        case .gap: return "指出缺口"
        case .reporting: return "報告進度"
        case .reaction: return "口語反應"
        case .connectedSpeech: return "連音弱讀"
        case .summarizing: return "總結"
        case .followUp: return "跟進"
        case .thanks: return "感謝"
        case .scheduling: return "約時間"
        }
    }
}

struct DialogueLine: Codable, Hashable, Sendable {
    var speaker: String
    var line: String
}

/// The single learning unit: a phrase or sentence pattern.
/// Content-library expressions have ids like `st-001`; user-captured ones start with `u-`.
struct Phrase: Identifiable, Codable, Hashable, Sendable {
    var id: String
    var text: String
    var track: Track
    var function: PhraseFunction
    var register: Register
    var meaningZh: String
    var usageZh: String
    /// English description of the situation; the flash-card front.
    var situation: String
    var example: String?
    /// What the other person said, for the "pick the natural response" game.
    var cue: String?
    /// Substring of `text` blanked out in the fill-the-gap game.
    var keyChunk: String?
    var dialogue: [DialogueLine]

    static let userIDPrefix = "u-"
    var isUserCreated: Bool { id.hasPrefix(Self.userIDPrefix) }
}

struct FrameworkStep: Codable, Hashable, Sendable {
    var title: String
    var detailZh: String
}

/// One framework per track (FORD, Progress → Blockers → Next steps, BLUF…).
struct Framework: Identifiable, Codable, Hashable, Sendable {
    var id: String
    var track: Track
    var name: String
    var summaryZh: String
    var steps: [FrameworkStep]
}

/// A plain → polished pair, with hand-written unnatural distractors.
struct Upgrade: Identifiable, Codable, Hashable, Sendable {
    var id: String
    var track: Track
    var plain: String
    var better: String
    var distractors: [String]
    var noteZh: String
}

struct DictionarySense: Codable, Hashable, Sendable {
    var gloss: String
    var tags: [String]
    var example: String?
}

struct DictionaryEntry: Codable, Hashable, Sendable {
    var word: String
    var pos: String
    var ipaUS: String?
    var ipaUK: String?
    var senses: [DictionarySense]
    var synonyms: [String]
}
