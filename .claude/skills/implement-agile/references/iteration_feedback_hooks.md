# Iteration Feedback Hooks

What to collect at end of each sprint and how it adjusts next sprint. Load this in Phase C.

## The 3 Scrum ceremonies (full L1 cadence)

### 1. Sprint Review (50 minutes)

**Goal**: stakeholder validation of what was built.

**Participants**: dev team + product owner (PI / supervisor) + any stakeholder.

**Format**:
- Demo each completed story (5-10 min per story)
- Stakeholder Q&A and feedback
- Backlog adjustments based on demo feedback

**Output**: revised backlog (some stories re-prioritized, new stories possibly added).

### 2. Sprint Retrospective (30 minutes)

**Goal**: team self-improvement.

**Participants**: dev team only (no stakeholder).

**Format**:
- "What went well" (3 items)
- "What didn't" (3 items)
- "1 process change for next sprint"

**Output**: 1 concrete process improvement for next sprint.

### 3. Sprint Planning (90 minutes)

**Goal**: commit to next sprint's scope.

**Participants**: dev team + product owner.

**Format**:
- Re-prioritize backlog based on Sprint Review feedback
- Select stories for next sprint (volume = velocity prediction)
- Refine estimates if needed
- Define sprint goal

**Output**: next sprint backlog locked.

## Per-sprint metrics to collect

Required (cite in `step6_sprint_plan.md` § Iteration Cadence):

| 指標 | 來源 | 合格閾值 | 用途 |
|---|---|---|---|
| Sprint completion rate | committed vs done stories | ≥ 80% | < 80% → over-committed; reduce scope next sprint |
| BDD pass rate | Step 5 CI logs | ≥ 90% | < 90% → BDD scenarios drifted from implementation |
| Velocity (story points) | self-reported | ±20% prediction | > 20% off twice → scope problem |
| Code Review turnaround | GitHub PR analytics | < 24h | > 24h → reviewer bottleneck |

Optional (for L1+ projects):

| 指標 | 來源 | 合格閾值 |
|---|---|---|
| Bug carryover | last sprint bugs not closed | 0 |
| Sprint goal achieved? | sprint review verdict | YES / NO |
| Stakeholder NPS | post-demo survey | ≥ 7/10 |

## Backlog adjustment rules

After every Sprint Review, the backlog adjusts based on signals:

1. **Stakeholder rejected a story** → add it to "needs rework" with new acceptance criteria
2. **Stakeholder requested a feature not in current backlog** → add as new story (Step 1 INVEST score it offline)
3. **Stakeholder accepted but raised concerns** → log as `concern_note` against the story; track for follow-up
4. **Team discovered architectural problem mid-sprint** → file as P0 issue against Step 2 architecture; may need to re-run Step 3-5 for affected stories

## Feedback channels (per Phase C)

- **Stakeholder weekly sync**: 30-min recurring meeting with PI / supervisor
- **Bug reports**: GitHub Issues with severity template (P0 / P1 / P2 / P3); P0 interrupts sprint
- **Knowledge gaps discovered mid-sprint**: append to `_unsupported_claims.md`; surfaces at next checkpoint
- **Process improvement ideas**: capture during Retro; review monthly

## Scale calibration

### L0 minimal cadence
- Sprint Review: 15 min self-demo (no stakeholder if 1 dev = product owner)
- Retro: 10 min self-reflection
- Planning: 30 min informal

### L1 standard cadence
- Full 50/30/90 ceremonies as above

### L2 enterprise cadence
- + weekly cross-team sync
- + monthly all-hands metrics review
- + quarterly OKR alignment session

## Anti-patterns

- **Skipping retro**: "we're too busy"; ironic because the retro is where you'd find out *why*
- **Demo theater**: demo only the polished parts, hide the broken; stakeholder feedback becomes worthless
- **Velocity as performance metric**: management uses team velocity for evaluation → team games velocity → estimation becomes useless
- **No backlog grooming between planning sessions**: backlog rots, planning becomes triage
