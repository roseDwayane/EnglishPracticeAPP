import XCTest
@testable import EnglishPractice

final class NotificationPlannerTests: XCTestCase {
    let cal = Fixtures.calendar

    func ids(_ prefix: String, _ n: Int) -> [String] { (0..<n).map { "\(prefix)\($0)" } }

    var plenty: NotificationCandidates {
        NotificationCandidates(
            new: [.casual: ids("nc", 100), .professional: ids("np", 100)],
            due: [.casual: ids("dc", 100), .professional: ids("dp", 100)]
        )
    }

    func testDefaultSlotsAreEvenlySpacedInWindow() {
        let day = Fixtures.date(2026, 12, 8)
        let slots = NotificationPlanner.slotTimes(settings: .default, day: day, calendar: cal)
        let hm = slots.map { cal.component(.hour, from: $0) * 60 + cal.component(.minute, from: $0) }
        XCTAssertEqual(hm, [540, 727, 915, 1102, 1290]) // 09:00, 12:07, 15:15, 18:22, 21:30
    }

    func testRespectsPendingCap() {
        let plan = NotificationPlanner.plan(settings: .default, candidates: plenty,
                                            now: Fixtures.date(2026, 12, 7, 0), calendar: cal,
                                            maxPending: 12, horizonDays: 7)
        XCTAssertEqual(plan.count, 12)
        XCTAssertEqual(plan.map(\.fireDate), plan.map(\.fireDate).sorted())
    }

    func testRegisterFollowsWorkHours() {
        // Monday 2026-12-07: 09:00, 12:07, 15:15 are inside 09:00–18:00; 18:22 and 21:30 are not.
        let plan = NotificationPlanner.plan(settings: .default, candidates: plenty,
                                            now: Fixtures.date(2026, 12, 7, 0), calendar: cal, horizonDays: 1)
        let registers: [Register] = plan.compactMap {
            if case let .expression(_, _, reg) = $0.kind { return reg } else { return nil }
        }
        XCTAssertEqual(registers, [.professional, .professional, .professional, .casual, .casual])
    }

    func testWeekendIsCasual() {
        // 2026-12-12 is a Saturday.
        let plan = NotificationPlanner.plan(settings: .default, candidates: plenty,
                                            now: Fixtures.date(2026, 12, 12, 0), calendar: cal, horizonDays: 1)
        for p in plan {
            guard case let .expression(_, _, reg) = p.kind else { return XCTFail() }
            XCTAssertEqual(reg, .casual)
        }
    }

    func testSixtyFortyNewToReview() {
        let plan = NotificationPlanner.plan(settings: .default, candidates: plenty,
                                            now: Fixtures.date(2026, 12, 7, 0), calendar: cal,
                                            maxPending: 50, horizonDays: 10)
        let reviews = plan.filter { if case .expression(_, true, _) = $0.kind { return true }; return false }.count
        XCTAssertEqual(plan.count, 50)
        XCTAssertEqual(reviews, 20)
    }

    func testFallsBackWhenPoolEmptyAndNeverRepeats() {
        let few = NotificationCandidates(new: [.casual: ["x", "y"]], due: [:])
        let plan = NotificationPlanner.plan(settings: .default, candidates: few,
                                            now: Fixtures.date(2026, 12, 7, 0), calendar: cal, horizonDays: 2)
        let ids = plan.compactMap { if case let .expression(id, _, _) = $0.kind { return id }; return nil }
        XCTAssertEqual(ids, ["x", "y"])
    }

    func testSkipsPastSlots() {
        let now = Fixtures.date(2026, 12, 7, 15)
        let plan = NotificationPlanner.plan(settings: .default, candidates: plenty, now: now, calendar: cal, horizonDays: 1)
        XCTAssertEqual(plan.count, 3) // 15:15, 18:22, 21:30
        XCTAssertTrue(plan.allSatisfy { $0.fireDate > now })
    }

    func testMeetingReminderTenMinutesBefore() {
        var settings = NotificationSettings.default
        settings.perDay = 0
        settings.meetings = [MeetingSlot(title: "Lab meeting", weekday: 3, minutes: 14 * 60)] // Tuesday 14:00
        let plan = NotificationPlanner.plan(settings: settings, candidates: plenty,
                                            now: Fixtures.date(2026, 12, 7, 0), calendar: cal, horizonDays: 7)
        XCTAssertEqual(plan.count, 1)
        XCTAssertEqual(plan[0].fireDate, Fixtures.date(2026, 12, 8, 13, 50))
        XCTAssertEqual(plan[0].kind, .meeting(title: "Lab meeting"))
    }

    func testDisabledPlansNothing() {
        var settings = NotificationSettings.default
        settings.enabled = false
        XCTAssertTrue(NotificationPlanner.plan(settings: settings, candidates: plenty,
                                               now: Fixtures.date(2026, 12, 7), calendar: cal).isEmpty)
    }
}
