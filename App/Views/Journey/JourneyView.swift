import SwiftUI

/// v1: each track's framework as an ordered route. Chapters, hearts and unlocking arrive in v2.
struct JourneyView: View {
    @Environment(AppModel.self) private var model

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: Theme.Spacing.xl) {
                    Text("Journey").font(Theme.Fonts.display(40)).foregroundStyle(Theme.Colors.textPrimary)
                    Text("每條軌道一個框架。章節路線與闖關在第二版。")
                        .font(Theme.Fonts.body).foregroundStyle(Theme.Colors.textSecondary)
                    ForEach(model.content?.frameworks ?? []) { framework in
                        FrameworkCard(framework: framework,
                                      phraseCount: model.allPhrases.filter { $0.track == framework.track }.count)
                    }
                }
                .padding(Theme.Spacing.l)
            }
            .screenBackground()
        }
    }
}

struct FrameworkCard: View {
    let framework: Framework
    let phraseCount: Int

    var body: some View {
        VStack(alignment: .leading, spacing: Theme.Spacing.m) {
            HStack {
                TrackChip(track: framework.track)
                Spacer()
                Text("\(phraseCount) 句").font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
            }
            Text(framework.name).font(Theme.Fonts.title).foregroundStyle(Theme.Colors.textPrimary)
            Text(framework.summaryZh).font(Theme.Fonts.body).foregroundStyle(Theme.Colors.textSecondary)
            VStack(alignment: .leading, spacing: Theme.Spacing.s) {
                ForEach(Array(framework.steps.enumerated()), id: \.offset) { index, step in
                    HStack(alignment: .top, spacing: Theme.Spacing.m) {
                        Text("\(index + 1)")
                            .font(.system(size: 14, weight: .bold, design: .serif))
                            .foregroundStyle(Theme.Colors.textOnLight)
                            .frame(width: 26, height: 26)
                            .background(Circle().fill(Theme.color(for: framework.track)))
                        VStack(alignment: .leading, spacing: 2) {
                            Text(step.title).font(Theme.Fonts.headline).foregroundStyle(Theme.Colors.textPrimary)
                            Text(step.detailZh).font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
                        }
                    }
                }
            }
        }
        .chunkyCard()
    }
}
