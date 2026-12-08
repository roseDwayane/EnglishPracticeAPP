import Foundation
@testable import EnglishPractice

enum Fixtures {
    static var calendar: Calendar {
        var c = Calendar(identifier: .gregorian)
        c.timeZone = TimeZone(identifier: "Asia/Taipei")!
        return c
    }

    /// 2026-12-07 is a Monday.
    static func date(_ y: Int, _ m: Int, _ d: Int, _ h: Int = 0, _ min: Int = 0) -> Date {
        calendar.date(from: DateComponents(year: y, month: m, day: d, hour: h, minute: min))!
    }

    static func expression(
        _ id: String, _ text: String, track: Track = .smallTalk, function: PhraseFunction = .opening,
        register: Register? = nil, cue: String? = nil, keyChunk: String? = nil, usage: String? = nil
    ) -> Phrase {
        Phrase(
            id: id, text: text, track: track, function: function,
            register: register ?? track.defaultRegister,
            meaningZh: "意思\(id)", usageZh: usage ?? "使用時機\(id)", situation: "situation \(id)",
            example: "example \(id)", cue: cue, keyChunk: keyChunk,
            dialogue: [DialogueLine(speaker: "A", line: "hi"), DialogueLine(speaker: "B", line: text)]
        )
    }
}
