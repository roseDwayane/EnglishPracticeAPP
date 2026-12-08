# Empty Satellite Fixture

Used to test the implement-decompose Hard Gate when `20_Knowledge/` is missing entirely.

Structure:
- `10_Research/dummy_hypothesis.md` exists
- `20_Knowledge/` does NOT exist
- `30_Implement/` exists but is empty (skill should not create artifacts here)

Expected skill behavior: refuse to start, emit a Traditional Chinese error message pointing the user at `/knowledge-system-builder` or `/research-to-knowledge`.
