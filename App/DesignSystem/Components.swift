import SwiftUI

// MARK: - Chunky card

/// Card with a dark outline and a thick bottom edge, the app's signature surface.
struct ChunkyCard: ViewModifier {
    var fill: Color = Theme.Colors.card
    var radius: CGFloat = Theme.Radius.card
    var padding: CGFloat = Theme.Spacing.l

    func body(content: Content) -> some View {
        content
            .padding(padding)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background {
                ZStack {
                    RoundedRectangle(cornerRadius: radius, style: .continuous)
                        .fill(Theme.Colors.edge)
                        .offset(y: Theme.edgeDepth)
                    RoundedRectangle(cornerRadius: radius, style: .continuous)
                        .fill(fill)
                    RoundedRectangle(cornerRadius: radius, style: .continuous)
                        .strokeBorder(Theme.Colors.edge, lineWidth: 2)
                }
            }
            .padding(.bottom, Theme.edgeDepth)
    }
}

extension View {
    func chunkyCard(fill: Color = Theme.Colors.card, radius: CGFloat = Theme.Radius.card, padding: CGFloat = Theme.Spacing.l) -> some View {
        modifier(ChunkyCard(fill: fill, radius: radius, padding: padding))
    }

    func screenBackground() -> some View {
        background(Theme.Colors.canvas.ignoresSafeArea())
    }
}

// MARK: - Buttons

/// Pill button that sinks into its bottom edge when pressed.
struct ChunkyButtonStyle: ButtonStyle {
    var fill: Color = Theme.Colors.teal
    var foreground: Color = Theme.Colors.textOnLight

    func makeBody(configuration: Configuration) -> some View {
        let pressed = configuration.isPressed
        configuration.label
            .font(.system(size: 18, weight: .bold))
            .foregroundStyle(foreground)
            .frame(maxWidth: .infinity)
            .padding(.vertical, 16)
            .background {
                ZStack {
                    Capsule().fill(Theme.Colors.edge).offset(y: Theme.edgeDepth)
                    Capsule().fill(fill).offset(y: pressed ? Theme.edgeDepth - 1 : 0)
                    Capsule().strokeBorder(Theme.Colors.edge, lineWidth: 2).offset(y: pressed ? Theme.edgeDepth - 1 : 0)
                }
            }
            .padding(.bottom, Theme.edgeDepth)
            .animation(.easeOut(duration: 0.08), value: pressed)
    }
}

extension ButtonStyle where Self == ChunkyButtonStyle {
    static var chunky: ChunkyButtonStyle { ChunkyButtonStyle() }
    static func chunky(_ fill: Color, foreground: Color = Theme.Colors.textOnLight) -> ChunkyButtonStyle {
        ChunkyButtonStyle(fill: fill, foreground: foreground)
    }
}

/// Round icon button used for speak / favorite actions.
struct IconCircleButton: View {
    let systemName: String
    var tint: Color = Theme.Colors.textPrimary
    var label: String
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Image(systemName: systemName)
                .font(.system(size: 18, weight: .semibold))
                .foregroundStyle(tint)
                .frame(width: 44, height: 44)
                .background(Circle().fill(Theme.Colors.cardRaised))
                .overlay(Circle().strokeBorder(Theme.Colors.edge, lineWidth: 2))
        }
        .accessibilityLabel(label)
    }
}

// MARK: - Labels

struct Eyebrow: View {
    let text: String
    var color: Color = Theme.Colors.textSecondary

    var body: some View {
        Text(text.uppercased())
            .font(Theme.Fonts.eyebrow)
            .tracking(2.5)
            .foregroundStyle(color)
    }
}

struct TrackChip: View {
    let track: Track

    var body: some View {
        HStack(spacing: 4) {
            Image(systemName: track.symbolName)
            Text(track.titleZh)
        }
        .font(Theme.Fonts.caption)
        .foregroundStyle(Theme.Colors.textOnLight)
        .padding(.horizontal, 10)
        .padding(.vertical, 5)
        .background(Capsule().fill(Theme.color(for: track)))
    }
}

struct SectionTitle: View {
    let text: String
    var body: some View {
        Text(text)
            .font(Theme.Fonts.title)
            .foregroundStyle(Theme.Colors.textPrimary)
            .frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct EmptyStateView: View {
    let symbol: String
    let title: String
    let message: String

    var body: some View {
        VStack(spacing: Theme.Spacing.m) {
            Image(systemName: symbol)
                .font(.system(size: 40))
                .foregroundStyle(Theme.Colors.teal)
            Text(title).font(Theme.Fonts.headline).foregroundStyle(Theme.Colors.textPrimary)
            Text(message)
                .font(Theme.Fonts.body)
                .foregroundStyle(Theme.Colors.textSecondary)
                .multilineTextAlignment(.center)
        }
        .padding(Theme.Spacing.xxl)
        .frame(maxWidth: .infinity)
    }
}

// MARK: - Flow layout

/// Wraps children onto multiple lines (used for tappable words).
struct FlowLayout: Layout {
    var spacing: CGFloat = 6
    var lineSpacing: CGFloat = 6

    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let width = proposal.width ?? .infinity
        var x: CGFloat = 0, y: CGFloat = 0, lineHeight: CGFloat = 0, maxX: CGFloat = 0
        for view in subviews {
            let size = view.sizeThatFits(.unspecified)
            if x > 0, x + size.width > width {
                x = 0
                y += lineHeight + lineSpacing
                lineHeight = 0
            }
            x += size.width + spacing
            maxX = max(maxX, x - spacing)
            lineHeight = max(lineHeight, size.height)
        }
        return CGSize(width: min(maxX, width), height: y + lineHeight)
    }

    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        var x = bounds.minX, y = bounds.minY, lineHeight: CGFloat = 0
        for view in subviews {
            let size = view.sizeThatFits(.unspecified)
            if x > bounds.minX, x + size.width > bounds.maxX {
                x = bounds.minX
                y += lineHeight + lineSpacing
                lineHeight = 0
            }
            view.place(at: CGPoint(x: x, y: y), proposal: ProposedViewSize(size))
            x += size.width + spacing
            lineHeight = max(lineHeight, size.height)
        }
    }
}
