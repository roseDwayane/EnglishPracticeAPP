# No-Step0 Fixture

Used to test that implement-userstory refuses to proceed when Step 0 artifacts are missing.

Structure:
- `10_Research/` exists but empty
- `20_Knowledge/P_dummy.md` exists (so Hard Gate from Step 0 wouldn't trigger)
- `30_Implement/20260524_empty/` exists but contains NO step0_*.md files

Expected skill behavior: refuse to proceed, with a Traditional Chinese error message pointing the user at `/implement decompose`.
