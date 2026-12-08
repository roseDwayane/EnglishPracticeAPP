import AVFoundation
import Foundation

enum Accent: String, CaseIterable, Codable, Identifiable {
    case american = "en-US"
    case british = "en-GB"

    var id: String { rawValue }
    var titleZh: String { self == .american ? "美式" : "英式" }
}

/// Text-to-speech for phrases and dialogue lines.
@MainActor
final class SpeechService {
    private let synthesizer = AVSpeechSynthesizer()

    func speak(_ text: String, accent: Accent) {
        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .spokenAudio, options: [.duckOthers])
        try? AVAudioSession.sharedInstance().setActive(true)
        if synthesizer.isSpeaking { synthesizer.stopSpeaking(at: .immediate) }
        let utterance = AVSpeechUtterance(string: text)
        utterance.voice = AVSpeechSynthesisVoice(language: accent.rawValue)
        utterance.rate = AVSpeechUtteranceDefaultSpeechRate * 0.95
        synthesizer.speak(utterance)
    }
}
