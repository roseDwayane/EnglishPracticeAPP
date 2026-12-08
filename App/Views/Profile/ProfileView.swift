import SwiftUI

struct ProfileView: View {
    @Environment(AppModel.self) private var model
    @State private var pending: Int?
    @State private var showAddMeeting = false

    var body: some View {
        @Bindable var settings = model.settings
        NavigationStack {
            Form {
                Section {
                    HStack(spacing: Theme.Spacing.m) {
                        StatTile(value: "\(model.progress.currentStreak())", label: "連續天數", tint: Theme.Colors.salmon)
                        StatTile(value: "\(model.progress.longestStreak())", label: "最長紀錄", tint: Theme.Colors.cream)
                        StatTile(value: "\(model.progress.states.count)", label: "複習中", tint: Theme.Colors.teal)
                    }
                    .listRowBackground(Color.clear)
                    .listRowInsets(EdgeInsets())
                }

                Section("通知") {
                    Toggle("定時通知", isOn: $settings.notifications.enabled)
                    Stepper("每天 \(settings.notifications.perDay) 則", value: $settings.notifications.perDay, in: 1...12)
                    MinutePicker(title: "開始", minutes: $settings.notifications.windowStartMinutes)
                    MinutePicker(title: "結束", minutes: $settings.notifications.windowEndMinutes)
                    Button("套用並重新排程") { reschedule() }
                    if let pending {
                        Text("目前待發 \(pending) 則").foregroundStyle(Theme.Colors.textSecondary)
                    }
                }

                Section {
                    MinutePicker(title: "上班開始", minutes: $settings.notifications.workStartMinutes)
                    MinutePicker(title: "上班結束", minutes: $settings.notifications.workEndMinutes)
                    WeekdayPicker(selection: $settings.notifications.workWeekdays)
                } header: {
                    Text("上班時段")
                } footer: {
                    Text("上班時段推專業表達（Meeting、Paper、Email、Speech），其他時段推日常表達。")
                }

                Section {
                    ForEach(settings.notifications.meetings) { meeting in
                        VStack(alignment: .leading) {
                            Text(meeting.title)
                            Text("\(WeekdayPicker.symbols[meeting.weekday - 1]) \(MinutePicker.format(meeting.minutes))")
                                .font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
                        }
                    }
                    .onDelete { settings.notifications.meetings.remove(atOffsets: $0) }
                    Button("新增會議") { showAddMeeting = true }
                } header: {
                    Text("固定會議")
                } footer: {
                    Text("會前 \(settings.notifications.meetingLeadMinutes) 分鐘提醒預演。")
                }

                Section("發音") {
                    Picker("朗讀口音", selection: $settings.accent) {
                        ForEach(Accent.allCases) { Text($0.titleZh).tag($0) }
                    }
                }

                Section("關於") {
                    LabeledContent("內容庫句數", value: model.content?.meta("phrase_count") ?? "—")
                    LabeledContent("字典條目", value: model.content?.meta("dictionary_count") ?? "—")
                    LabeledContent("版本", value: Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "—")
                }
            }
            .scrollContentBackground(.hidden)
            .screenBackground()
            .navigationTitle("Profile")
            .sheet(isPresented: $showAddMeeting) {
                AddMeetingSheet { settings.notifications.meetings.append($0); reschedule() }
            }
            .task { pending = await model.notifications.pendingCount() }
        }
    }

    private func reschedule() {
        Task {
            await model.rescheduleNotifications()
            pending = await model.notifications.pendingCount()
        }
    }
}

struct StatTile: View {
    let value: String
    let label: String
    let tint: Color

    var body: some View {
        VStack(spacing: 2) {
            Text(value).font(Theme.Fonts.display(28)).foregroundStyle(tint)
            Text(label).font(Theme.Fonts.caption).foregroundStyle(Theme.Colors.textSecondary)
        }
        .frame(maxWidth: .infinity)
        .chunkyCard(padding: Theme.Spacing.m)
    }
}

/// Edits "minutes after midnight" with a time picker.
struct MinutePicker: View {
    let title: String
    @Binding var minutes: Int

    static func format(_ minutes: Int) -> String { String(format: "%02d:%02d", minutes / 60, minutes % 60) }

    var body: some View {
        DatePicker(title, selection: Binding(
            get: { Calendar.current.date(bySettingHour: minutes / 60, minute: minutes % 60, second: 0, of: .now) ?? .now },
            set: {
                let c = Calendar.current.dateComponents([.hour, .minute], from: $0)
                minutes = (c.hour ?? 0) * 60 + (c.minute ?? 0)
            }
        ), displayedComponents: .hourAndMinute)
    }
}

struct WeekdayPicker: View {
    @Binding var selection: Set<Int>
    static let symbols = ["日", "一", "二", "三", "四", "五", "六"]

    var body: some View {
        HStack {
            ForEach(1...7, id: \.self) { day in
                let on = selection.contains(day)
                Button(Self.symbols[day - 1]) {
                    if on { selection.remove(day) } else { selection.insert(day) }
                }
                .buttonStyle(.plain)
                .frame(width: 34, height: 34)
                .foregroundStyle(on ? Theme.Colors.textOnLight : Theme.Colors.textPrimary)
                .background(Circle().fill(on ? Theme.Colors.teal : Theme.Colors.cardRaised))
                .accessibilityLabel("星期\(Self.symbols[day - 1])")
                .accessibilityAddTraits(on ? .isSelected : [])
            }
        }
        .frame(maxWidth: .infinity)
    }
}

struct AddMeetingSheet: View {
    @Environment(\.dismiss) private var dismiss
    let onSave: (MeetingSlot) -> Void
    @State private var title = "Lab meeting"
    @State private var weekday = 2
    @State private var minutes = 14 * 60

    var body: some View {
        NavigationStack {
            Form {
                TextField("會議名稱", text: $title)
                Picker("星期", selection: $weekday) {
                    ForEach(1...7, id: \.self) { Text("星期\(WeekdayPicker.symbols[$0 - 1])").tag($0) }
                }
                MinutePicker(title: "開始時間", minutes: $minutes)
            }
            .navigationTitle("新增固定會議")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("取消") { dismiss() } }
                ToolbarItem(placement: .confirmationAction) {
                    Button("加入") {
                        onSave(MeetingSlot(title: title.isEmpty ? "Meeting" : title, weekday: weekday, minutes: minutes))
                        dismiss()
                    }
                }
            }
        }
        .presentationDetents([.medium])
    }
}
