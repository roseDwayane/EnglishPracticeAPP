import SwiftUI

/// Design tokens: dark-grey canvas, teal primary, salmon and cream accents,
/// serif display titles, chunky cards with a thick dark bottom edge.
enum Theme {
    enum Colors {
        static let canvas = Color(hex: 0x2A2A2A)
        static let canvasDeep = Color(hex: 0x1F1F1F)
        static let card = Color(hex: 0x3B3B3B)
        static let cardRaised = Color(hex: 0x454545)
        static let edge = Color.black
        static let teal = Color(hex: 0x9CC1C4)
        static let tealDeep = Color(hex: 0x6E9A9E)
        static let salmon = Color(hex: 0xE5958A)
        static let cream = Color(hex: 0xEFEAE0)
        static let green = Color(hex: 0xB4CF8C)
        static let textPrimary = Color(hex: 0xF2F0EB)
        static let textSecondary = Color(hex: 0xA9A6A0)
        static let textOnLight = Color(hex: 0x1C1C1C)
    }

    enum Spacing {
        static let xs: CGFloat = 4
        static let s: CGFloat = 8
        static let m: CGFloat = 12
        static let l: CGFloat = 16
        static let xl: CGFloat = 24
        static let xxl: CGFloat = 32
    }

    enum Radius {
        static let card: CGFloat = 22
        static let button: CGFloat = 28
        static let chip: CGFloat = 14
    }

    /// Height of the thick bottom edge under cards and buttons.
    static let edgeDepth: CGFloat = 5

    enum Fonts {
        static func display(_ size: CGFloat) -> Font { .system(size: size, weight: .bold, design: .serif) }
        static let title = Font.system(size: 22, weight: .semibold, design: .serif)
        static let headline = Font.system(size: 17, weight: .semibold)
        static let body = Font.system(size: 16)
        static let caption = Font.system(size: 13, weight: .medium)
        /// Letter-spaced uppercase eyebrow ("CHAPTER 1 · GAME 1" style).
        static let eyebrow = Font.system(size: 12, weight: .bold)
    }

    static func color(for track: Track) -> Color {
        switch track {
        case .igListening: return Colors.salmon
        case .speech: return Color(hex: 0xD9C08A)
        case .smallTalk: return Colors.teal
        case .meeting: return Colors.green
        case .paper: return Color(hex: 0xB9A7D6)
        case .email: return Colors.cream
        }
    }
}

extension Color {
    init(hex: UInt32, opacity: Double = 1) {
        self.init(
            .sRGB,
            red: Double((hex >> 16) & 0xFF) / 255,
            green: Double((hex >> 8) & 0xFF) / 255,
            blue: Double(hex & 0xFF) / 255,
            opacity: opacity
        )
    }
}
