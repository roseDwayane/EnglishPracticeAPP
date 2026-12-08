import XCTest
@testable import EnglishPractice

final class StudyPlannerTests: XCTestCase {
    let cal = Fixtures.calendar
    let now = Fixtures.date(2026, 12, 8, 10)

    func testStreakCountsTodayAndBackwards() {
        let days: Set<String> = ["2026-12-06", "2026-12-07", "2026-12-08"]
        XCTAssertEqual(StreakCalculator.current(practiceDays: days, today: now, calendar: cal), 3)
    }

    func testStreakSurvivesUntilTodayEnds() {
        let days: Set<String> = ["2026-12-06", "2026-12-07"]
        XCTAssertEqual(StreakCalculator.current(practiceDays: days, today: now, calendar: cal), 2)
    }

    func testStreakBrokenByGap() {
        let days: Set<String> = ["2026-12-05", "2026-12-06"]
        XCTAssertEqual(StreakCalculator.current(practiceDays: days, today: now, calendar: cal), 0)
    }

    func testLongestStreak() {
        let days: Set<String> = ["2026-11-28", "2026-11-29", "2026-11-30", "2026-12-01", "2026-12-05", "2026-12-06"]
        XCTAssertEqual(StreakCalculator.longest(practiceDays: days, calendar: cal), 4)
    }

    func testDayKeyUsesCalendarTimeZone() {
        XCTAssertEqual(StreakCalculator.dayKey(for: Fixtures.date(2026, 12, 8, 23, 59), calendar: cal), "2026-12-08")
    }

    func testTodayPutsDueFirstThenPriorityTracks() {
        let all = [
            Fixtures.expression("p1", "paper one", track: .paper),
            Fixtures.expression("m1", "meeting one", track: .meeting),
            Fixtures.expression("s1", "small one", track: .smallTalk),
            Fixtures.expression("e1", "email one", track: .email),
        ]
        var due = ReviewState.new(now: now)
        due.due = now.addingTimeInterval(-60)
        var later = ReviewState.new(now: now)
        later.due = now.addingTimeInterval(86_400)
        let picks = StudyPlanner.todaysExpressions(all: all, states: ["e1": due, "p1": later], now: now, count: 3)
        XCTAssertEqual(picks.map(\.id), ["e1", "s1", "m1"])
    }

    func testNotificationCandidatesSplitByRegister() {
        let all = [
            Fixtures.expression("s1", "a", track: .smallTalk),
            Fixtures.expression("m1", "b", track: .meeting),
            Fixtures.expression("m2", "c", track: .meeting),
        ]
        var st = ReviewState.new(now: now)
        st.due = now.addingTimeInterval(3 * 86_400)
        let c = StudyPlanner.notificationCandidates(all: all, states: ["m2": st], until: now.addingTimeInterval(7 * 86_400))
        XCTAssertEqual(c.new[.casual], ["s1"])
        XCTAssertEqual(c.new[.professional], ["m1"])
        XCTAssertEqual(c.due[.professional], ["m2"])
    }

    func testGeminiBriefMentionsSceneAndEveryExpression() {
        let picks = [Fixtures.expression("a", "Mind if I join you?"), Fixtures.expression("b", "What got you into that?")]
        let brief = GeminiBriefBuilder.smallTalk(expressions: picks, scene: "a coffee break in the lab")
        XCTAssertTrue(brief.contains("a coffee break in the lab"))
        XCTAssertTrue(brief.contains("- Mind if I join you?"))
        XCTAssertTrue(brief.contains("- What got you into that?"))
    }
}
