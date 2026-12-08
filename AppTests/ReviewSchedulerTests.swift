import XCTest
@testable import EnglishPractice

final class ReviewSchedulerTests: XCTestCase {
    let now = Fixtures.date(2026, 12, 8, 10)

    func testFirstGoodIsDueTomorrow() {
        let s = ReviewScheduler.review(.new(now: now), grade: .good, now: now)
        XCTAssertEqual(s.intervalDays, 1)
        XCTAssertEqual(s.due, now.addingTimeInterval(86_400))
        XCTAssertEqual(s.repetitions, 1)
        XCTAssertEqual(s.lastReviewed, now)
    }

    func testIntervalsGrowWithConsecutiveGoods() {
        var s = ReviewState.new(now: now)
        var intervals: [Double] = []
        for _ in 0..<4 {
            s = ReviewScheduler.review(s, grade: .good, now: now)
            intervals.append(s.intervalDays)
        }
        XCTAssertEqual(intervals, [1, 3, 8, 20])
    }

    func testAgainResetsAndComesBackSameDay() {
        var s = ReviewState.new(now: now)
        s = ReviewScheduler.review(s, grade: .good, now: now)
        s = ReviewScheduler.review(s, grade: .good, now: now)
        s = ReviewScheduler.review(s, grade: .again, now: now)
        XCTAssertEqual(s.repetitions, 0)
        XCTAssertEqual(s.lapses, 1)
        XCTAssertEqual(s.intervalDays, 0)
        XCTAssertEqual(s.ease, 2.3, accuracy: 1e-9)
        XCTAssertTrue(Fixtures.calendar.isDate(s.due, inSameDayAs: now))
        XCTAssertGreaterThan(s.due, now)
    }

    func testEaseNeverDropsBelowMinimum() {
        var s = ReviewState.new(now: now)
        for _ in 0..<20 { s = ReviewScheduler.review(s, grade: .again, now: now) }
        XCTAssertEqual(s.ease, ReviewState.minimumEase, accuracy: 1e-9)
    }

    func testEasyJumpsFurtherThanGood() {
        let good = ReviewScheduler.review(.new(now: now), grade: .good, now: now)
        let easy = ReviewScheduler.review(.new(now: now), grade: .easy, now: now)
        XCTAssertGreaterThan(easy.intervalDays, good.intervalDays)
        XCTAssertGreaterThan(easy.ease, good.ease)
    }

    func testIsDue() {
        let s = ReviewState.new(now: now)
        XCTAssertTrue(s.isDue(at: now))
        XCTAssertFalse(ReviewScheduler.review(s, grade: .good, now: now).isDue(at: now))
    }
}
