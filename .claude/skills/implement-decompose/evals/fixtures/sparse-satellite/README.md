# Sparse Satellite Fixture

Used to test the implement-decompose Hard Gate when `20_Knowledge/` exists but contains fewer than 5 cards.

Structure:
- `10_Research/dummy_hypothesis.md` exists
- `20_Knowledge/` exists with 3 P cards (below threshold of 5)
- `30_Implement/` exists but is empty

Expected skill behavior: warn in Traditional Chinese that card count is below threshold, mention `--force` flag as override, do NOT proceed without it.
