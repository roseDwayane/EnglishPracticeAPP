# Oversized Story Fixture

Used to test that implement-userstory triggers Use Case escalation when stories score S ≤ 2 or E ≤ 2.

The functional requirements paragraph deliberately bundles 5 subsystems × 18-24 months of work into one description. Any reasonable user story extracted from it should score S=1-2 (multi-sprint).

Expected skill behavior:
- Produce step1_user_stories.md with 3-10 stories
- At least 2-3 stories score S ≤ 2
- Auto-escalate those stories into step1_use_cases.md with full Preconditions / Main Flow / Alternative Flows / Exception Flows / Postconditions
- Update step0_implement_session.json with step1_escalated_use_cases > 0
