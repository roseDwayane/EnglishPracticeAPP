import SwiftData
import XCTest
@testable import EnglishPractice

@MainActor
final class ProgressStoreTests: XCTestCase {
    var container: ModelContainer!
    var store: ProgressStore!
    let now = Fixtures.date(2026, 12, 8, 10)

    override func setUpWithError() throws {
        container = try UserDataSchema.container(inMemory: true)
        store = ProgressStore(context: container.mainContext, calendar: Fixtures.calendar)
    }

    func testRecordGoodCreatesReviewStateAndPracticeDay() {
        store.record(phraseID: "st-001", grade: .good, now: now)
        XCTAssertEqual(store.states["st-001"]?.intervalDays, 1)
        XCTAssertEqual(store.practiceDays, ["2026-12-08"])
        XCTAssertEqual(store.currentStreak(now: now), 1)
    }

    func testAgainComesBackToday() {
        store.record(phraseID: "st-001", grade: .good, now: now)
        store.record(phraseID: "st-001", grade: .again, now: now)
        let state = store.states["st-001"]
        XCTAssertEqual(state?.lapses, 1)
        XCTAssertTrue(Fixtures.calendar.isDate(state!.due, inSameDayAs: now))
    }

    func testFavoritesPersistAcrossStores() {
        store.toggleFavorite("mt-001")
        let reopened = ProgressStore(context: container.mainContext, calendar: Fixtures.calendar)
        XCTAssertTrue(reopened.isFavorite("mt-001"))
        XCTAssertNil(reopened.states["mt-001"], "favoriting alone does not schedule a review")
        reopened.toggleFavorite("mt-001")
        XCTAssertFalse(reopened.isFavorite("mt-001"))
    }

    func testCapturedPhraseIsDueImmediately() {
        let phrase = store.addUserPhrase(text: "  I'm gonna be honest  ", track: .igListening, meaningZh: "", note: "", now: now)
        XCTAssertTrue(phrase.isUserCreated)
        XCTAssertEqual(phrase.text, "I'm gonna be honest")
        XCTAssertEqual(store.userPhrases.map(\.id), [phrase.id])
        XCTAssertEqual(store.states[phrase.id]?.isDue(at: now), true)
        XCTAssertEqual(store.dueCount(among: store.userPhrases, now: now), 1)

        store.deleteUserPhrase(id: phrase.id)
        XCTAssertTrue(store.userPhrases.isEmpty)
        XCTAssertNil(store.states[phrase.id])
    }

    func testIntroduceSetsFirstReviewNextDayOnlyOnce() {
        store.introduce(phraseID: "st-002", at: now)
        XCTAssertEqual(store.states["st-002"]?.due, now.addingTimeInterval(86_400))
        store.record(phraseID: "st-002", grade: .good, now: now)
        let afterReview = store.states["st-002"]
        store.introduce(phraseID: "st-002", at: now.addingTimeInterval(3600))
        XCTAssertEqual(store.states["st-002"], afterReview)
    }
}
