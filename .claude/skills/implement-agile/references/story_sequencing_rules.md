# Story Sequencing Rules

How to detect dependencies between user stories and identify the critical path. Load this in Phase A.

## Dependency types

### Hard dependency
Story B cannot start until Story A is fully done. Forces sequential scheduling.

Signs:
- B's "Given" clause requires an artifact A produces
- B's Onion module imports a module A creates
- A and B touch the same Aggregate Root and B mutates state A initialized

### Soft dependency
Story B can start with a mocked version of A's output, but needs A's real output before going to production.

Signs:
- B's "When" clause calls into an interface that A implements
- The interface (ABC) exists but the concrete implementation is A's job
- B can be developed against fakes; integration tests need A real

### No dependency
A and B can run fully in parallel.

Signs:
- Disjoint Onion modules
- Different Bounded Contexts
- INVEST I scores ≥ 4 on both

## Dependency detection heuristics

### Heuristic 1 — INVEST I score
- Story I ≥ 4: probably no dependency
- Story I = 3: 1-2 soft dependencies
- Story I = 2: hard dependency exists, trace it
- Story I ≤ 1: multiple hard dependencies; needs UC decomposition first

### Heuristic 2 — Shared Onion module
List the Onion modules each story touches (from Step 2 / Step 3 references). Shared modules between two stories = likely sequencing constraint.

### Heuristic 3 — Aggregate Root sharing
At L1+, stories sharing an Aggregate Root must sequence within that aggregate's consistency boundary. Two stories cannot atomically mutate the same aggregate in parallel.

### Heuristic 4 — Knowledge card overlap
Stories citing the same `[[CARD_ID]]` may share a domain concept; not always a dependency but a coordination hint.

### Heuristic 5 — Story "我想要" verb chains
If Story B's "我想要" starts with "based on the [output of Story A]...", that's a textual dependency signal.

## Identifying the critical path

The critical path is the **longest chain of hard dependencies**.

Algorithm:
1. Build a DAG: nodes = stories/UCs, edges = hard dependencies
2. Topological sort
3. For each node, compute `longest_path_to(node) = max(longest_path_to(p) for p in predecessors) + estimated_sprints(node)`
4. The node with the maximum value is the end of the critical path; trace back to find the chain

For LLM-driven analysis, this can be done by inspection at L0/L1 scale (typically ≤ 15 nodes).

## Visualizing the dependency graph

Use ASCII art in `step6_sprint_plan.md`:

```text
[Story 1] ──hard──▶ [UC-1] ──hard──▶ [Story 2] ──hard──▶ [Story 5]
                       │
                       └──hard──▶ [Story 3]

[Story 7] (no dependency, can start any time)
```

For complex graphs (L2 with 20+ stories), use a markdown table instead of ASCII:

```markdown
| Story | Hard prereqs | Soft prereqs | Successors |
|-------|--------------|--------------|------------|
| Story 1 | — | — | UC-1 |
| UC-1 | Story 1 | — | Story 2, Story 3 |
| Story 2 | UC-1 | — | Story 5 |
```

## When to break dependencies

If the critical path is too long (project unfeasible), look for opportunities to:

1. **Soften hard dependencies**: can Story B work against a fake interface initially? Then the dependency becomes soft → B can start in parallel.
2. **Split the upstream**: if Story A is huge, split it; the downstream may only need part of A.
3. **Re-scope**: drop low-value stories on the critical path (sacrifice scope for schedule).
4. **Parallel test runs**: if the bottleneck is test execution time (not code), use Step 5's CI/CD parallelization.

Document the chosen mitigation in `step6_sprint_plan.md` § Phase D (Seed Correction or new section).

## Anti-patterns

- **Assuming all stories are independent**: stories rarely are; the work of Phase A is exactly to find the dependencies
- **Treating "code reuse" as dependency**: if Story A and B both use `EEGSegment` dataclass, that's shared infrastructure, not a sequencing dependency
- **Critical path = "story I personally find hardest"**: critical path is about dependency chain length, not difficulty
- **Single-story critical path**: if your critical path is 1 node, you've either ignored real dependencies or the project genuinely is trivial (and probably L0)
