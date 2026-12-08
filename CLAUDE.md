# CLAUDE.md

Guidance for Claude Code in this repository.

## Project

Self-use iOS app (Swift/SwiftUI, iOS 17+) for practising English phrases across six tracks (Instagram, Speech, Small talk, Meeting, Paper, Email). No backend: content ships as a read-only SQLite file, user progress lives in SwiftData. Conversation practice is handed off to the Gemini app via copy-paste prompts. Plan: `docs/PLAN.md`; v1 spec, user stories and decisions: `docs/IMPLEMENTATION_SPEC.md`.

## Build & test

```bash
xcodegen generate                      # .xcodeproj is generated, never committed
DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer xcodebuild -project EnglishPractice.xcodeproj -scheme EnglishPractice -destination 'platform=iOS Simulator,name=iPhone 17 Pro' test
python3 -m unittest discover -s pipeline/tests   # content pipeline tests (stdlib only)
./Scripts/dependency_rules.sh                    # domain layer may import Foundation only
```

xcode-select points at CommandLineTools on this machine, so every `xcodebuild`/`simctl` call needs the `DEVELOPER_DIR` prefix. The `test` action runs unit tests (`AppTests/`) and a UI smoke test (`AppUITests/`, ~70 s) that walks every v1 flow once; add `-only-testing:EnglishPracticeTests` for a fast run. Launch arguments: `-initialTab library|journey|practice|profile` opens a tab directly (handy for simulator screenshots); `-uiTesting` uses a throwaway in-memory store.

SwiftUI gotcha seen here: `onAppear`/`task` on a view that renders nothing (e.g. an empty `Group` while state is nil) never fires — keep a non-empty container.

## Content

- Seeds live in `content/` as JSON (`phrases/<track>.json`, `frameworks.json`, `upgrades.json`, `dictionary.json`).
- After editing seeds: `python3 pipeline/build.py content` and commit the regenerated `App/Resources/content.sqlite`. CI runs `build.py check` and fails if the two drift.
- `python3 pipeline/build.py stats` shows counts per track and how many phrases have `cue` / `keyChunk` (the material the respond and gap games need).
- `python3 pipeline/build.py dictionary <kaikki.jsonl>` filters a kaikki.org dump to words used in the seeds and prints field coverage. Raw dumps go in `pipeline/data/` (gitignored).
- Phrase ids are prefixed by track (`st-`, `mt-`, `ig-`, `sp-`, `pa-`, `em-`); user-captured phrases use `u-`.

## Architecture (Onion, see spec §3)

- **Domain** — `App/Models/*.swift` and `App/Services/Engines/`: value types and pure functions (`ReviewScheduler`, `QuizEngine`, `NotificationPlanner`, `StudyPlanner`, `StreakCalculator`, `GeminiBriefBuilder`). Foundation only; time and randomness are parameters. Put new rules here first and unit-test them.
- **Application** — `App/ViewModels/` (`AppModel` root state, `QuizSession`, `FlashcardSession`) and `ProgressStore`.
- **Adapters** — `ContentStore` (SQLite3), `App/Models/Persistence/` (SwiftData `@Model`s), `NotificationService`, `SpeechService`, `SettingsStore`.
- **UI** — `App/Views/` per tab, `App/DesignSystem/` (`Theme` tokens, `chunkyCard`, `.chunky` button style). Use the design system rather than ad hoc styling.

The domain type for a phrase is `Phrase`, not `Expression` (Foundation has its own `Expression`).

Notifications use a rolling schedule: on every foreground `AppModel.rescheduleNotifications()` replaces all pending requests (cap 60). New phrases whose notification has already fired are marked introduced so they move to the review pool.

## Conventions

- `@Observable` + `@MainActor` for state; async/await; no third-party packages, no CocoaPods.
- Commit messages: Conventional Commits (`feat(scope): …`).
- Visual reference screenshots in `Vocabulary/` are for mechanics and mood only; don't copy their names, illustrations or text.
