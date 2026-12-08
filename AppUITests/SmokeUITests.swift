import XCTest

/// One pass through every v1 flow, so each screen has run at least once (not just compiled).
final class SmokeUITests: XCTestCase {
    var app: XCUIApplication!

    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication()
        app.launchArguments = ["-uiTesting"]
    }

    private func launch(tab: String? = nil) {
        if let tab { app.launchArguments += ["-initialTab", tab] }
        app.launch()
    }

    func testTodayShowsPhrasesAndGeminiBriefCopies() {
        launch()
        XCTAssertTrue(app.staticTexts["今日表達"].waitForExistence(timeout: 5))
        XCTAssertTrue(app.staticTexts["Mind if I join you?"].exists)
        let brief = app.buttons.containing(NSPredicate(format: "label BEGINSWITH 'Small talk 練習簡報'")).firstMatch
        while !brief.isHittable { app.swipeUp() }
        brief.tap()
        XCTAssertTrue(app.staticTexts["Small talk 練習簡報"].waitForExistence(timeout: 3))
        app.swipeUp()
        let copy = app.buttons["複製指令"]
        XCTAssertTrue(copy.waitForExistence(timeout: 3))
        copy.tap()
        XCTAssertTrue(app.buttons["已複製"].waitForExistence(timeout: 2))
    }

    func testFlashcardsFlipAndGrade() {
        launch(tab: "practice")
        app.staticTexts["Flash cards"].tap()
        let counter = app.staticTexts["flashcardCounter"]
        XCTAssertTrue(counter.waitForExistence(timeout: 3))
        XCTAssertTrue(counter.label.hasPrefix("1 / "))
        app.buttons["翻面"].tap()
        app.buttons["會"].tap()
        XCTAssertTrue(counter.label.hasPrefix("2 / "), counter.label)
    }

    func testEveryQuizKindRunsAQuestion() {
        launch(tab: "practice")
        for title in ["接話", "情境配對", "升級說法", "補語塊"] {
            let tile = app.staticTexts[title]
            if !tile.isHittable { app.swipeUp() }
            tile.tap()
            let option = app.buttons["quizOption0"]
            XCTAssertTrue(option.waitForExistence(timeout: 3), "\(title) produced no question")
            option.tap()
            let next = app.buttons["quizNext"]
            XCTAssertTrue(next.waitForExistence(timeout: 2))
            XCTAssertTrue(next.isHittable, "\(title): next button must be reachable")
            next.tap()
            app.navigationBars.buttons.element(boundBy: 0).tap()
        }
    }

    func testCaptureCreatesPhraseInInbox() {
        launch()
        app.buttons["收句"].tap()
        let field = app.textFields["e.g. I'm gonna be honest with you"]
        XCTAssertTrue(field.waitForExistence(timeout: 3))
        field.tap()
        field.typeText("Lowkey obsessed with this song")
        app.buttons["收進句庫"].tap()
        XCTAssertTrue(app.buttons["obsessed"].waitForExistence(timeout: 3), "detail of the saved phrase")
        app.navigationBars.buttons.element(boundBy: 0).tap()   // back to the capture form
        app.buttons["取消"].tap()
        app.buttons["Library"].tap()
        app.buttons["收句匣, 1"].tap()
        XCTAssertTrue(app.staticTexts["Lowkey obsessed with this song"].waitForExistence(timeout: 3))
    }

    func testLibraryDetailFavoriteAndDictionary() {
        launch(tab: "library")
        app.buttons["說·Small talk"].tap()
        app.buttons.containing(NSPredicate(format: "label BEGINSWITH 'Mind if I join you?'")).firstMatch.tap()
        let favorite = app.buttons["收藏"]
        XCTAssertTrue(favorite.waitForExistence(timeout: 3))
        favorite.tap()
        app.buttons["join"].tap()
        XCTAssertTrue(app.navigationBars["join"].waitForExistence(timeout: 5), "dictionary sheet")
    }

    func testJourneyAndProfileRender() {
        launch(tab: "journey")
        XCTAssertTrue(app.staticTexts["FORD + answer, add, ask"].waitForExistence(timeout: 3))
        app.buttons["Profile"].tap()
        XCTAssertTrue(app.staticTexts["連續天數"].waitForExistence(timeout: 3))
    }
}
