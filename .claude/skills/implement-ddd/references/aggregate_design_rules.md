# Aggregate Root Design Rules (L1+ only)

How to choose Aggregate Roots and define their invariants. Load this in Phase C if your recommended level is L1 or L2.

Skip this file entirely if you're at L0 (no Aggregates).

## What an Aggregate is — and isn't

An **Aggregate** is a cluster of domain objects treated as a unit for data changes. The **Aggregate Root** is the only entity outside callers may reference directly; everything inside the aggregate mutates through the root.

It is NOT:
- A "model" or "entity" by itself — those words are too generic
- A database row — aggregates can span multiple tables, and one table can serve multiple aggregates
- A use case / service — those orchestrate aggregates, not contain them

Source: Vernon, *Implementing DDD* Ch. 10 "Aggregates" + Evans, *Domain-Driven Design* Ch. 6.

## The "consistency boundary" rule

The single most important design rule: **inside an aggregate, all invariants must hold transactionally. Across aggregates, eventual consistency is acceptable.**

If you find yourself wanting to atomically modify state across two aggregates, you've drawn the boundary wrong. Either:
- Merge them into one aggregate (if the consistency need is real)
- Split into two aggregates connected by Domain Events (if the consistency need is "eventual")

## Choosing an Aggregate Root per Bounded Context

For each Bounded Context, ask: "what is the smallest set of state that must stay consistent at all times?"

Examples from M2's worked projects:

### SAPL-EEG Pretraining Pipeline context
- **Candidate**: `PretrainingRun` (encompasses run_id, hyperparameters, training_loss, checkpoint_uri)
- **Invariants**:
  1. training_loss values must be monotonically tracked (no time-travel)
  2. checkpoint_uri may be set only after the run reaches status="completed"
  3. hyperparameters are immutable post-creation
- **NOT inside**: corpus metadata (that's its own aggregate or context); evaluation metrics (different context)

### Subscription Lifecycle context (Django billing example)
- **Candidate**: `Subscription`
- **Invariants**:
  1. status transitions follow trial → active → past_due → canceled (no skips)
  2. plan changes during active state must produce a Proration record atomically
  3. seat count cannot exceed plan.max_seats

### Inventory Sync context (MegaProject example)
- **Candidate**: `WarehouseInventory`
- **Invariants**:
  1. on-hand quantity ≥ 0 (no negative inventory)
  2. reserved + available = on-hand (mass balance)
  3. legacy WMS sync must complete before exposing inventory to other contexts (this triggers Anti-Corruption Layer at L2)

## Writing the Aggregate Root spec in `step3_ddd_model.md`

Template (繁中):

```markdown
### Aggregate Root: PretrainingRun（{Bounded Context: Pretraining Pipeline}）

**核心不變式 (Invariants)**:
1. training_loss 之歷史紀錄為 append-only（不可竄改過去 loss）
2. checkpoint_uri 僅於 status = "completed" 時可寫入
3. hyperparameters 自 create 時刻起為 immutable

**內含 Entities**:
- `PretrainingRun` (root, 含 run_id, status, hyperparameters)
- `LossHistory` (內含 entity, append-only)
- `CheckpointArtifact` (root 透過 checkpoint_uri 引用，本身屬 Evaluation context 之 entity)

**Repository ABC 介面** (in Application Layer per Step 2):
```python
class PretrainingRunRepo(ABC):
    def get_by_id(self, run_id: str) -> PretrainingRun | None: ...
    def save(self, run: PretrainingRun) -> None: ...
    def list_active(self) -> list[PretrainingRun]: ...
```

**Knowledge 錨點**: [[F22_LEM_Pretraining_Objective]]、[[L04_LEM_Eval_Pretraining_Feedback_Failure]]

**設計理由 (繁中 50-100 字)**:
此聚合鎖定「單一預訓練 run 之內部一致性」。loss history append-only 與 checkpoint_uri 唯有 completed 才能寫入這兩條不變式，直接對應 [[L04]] 所述「跨受試者塌陷」之回饋失敗模式：若允許中途修改 checkpoint，下游 Evaluation context 將無法可靠重現結果。
```

## Aggregate sizing rules

### Too big (over-aggregating)
**Smell**: Aggregate has 10+ entities; "save" mutates a lot of state at once; concurrent users frequently conflict.

**Fix**: split into smaller aggregates by finding sub-invariant clusters. Some invariants are local (only the root cares); others are global (cross-entity). The local ones can become their own aggregates connected by Domain Events.

### Too small (under-aggregating)
**Smell**: Aggregate has only 1 entity; the "Repository" is just a CRUD wrapper around a dict.

**Fix**: this is OK if the entity genuinely is the consistency boundary. But often it means the aggregate should absorb a few neighboring entities to enforce a multi-field invariant.

### Just right (the test)
**Heuristic**: an aggregate is well-sized if the team can describe its invariants in 3-5 sentences AND if 95% of business rule violations would be caught by enforcing those invariants at the root.

## Common mistakes

### Mistake 1: Aggregates as "groups of related tables"
**Wrong**: "`User` aggregate contains User, UserProfile, UserPreference because they're all about users."
**Right**: split by invariants. UserProfile has no cross-row invariant with User; let it be a separate value object or aggregate.

### Mistake 2: Putting "view" data in aggregates
**Wrong**: Aggregate contains pre-computed display strings, sort orders, cached metrics.
**Right**: views are an Adapter / Application concern. Aggregates contain canonical state.

### Mistake 3: Aggregate spans Bounded Contexts
**Wrong**: One Aggregate's invariants mention entities from a different Bounded Context.
**Right**: aggregates are intra-context. If you need cross-context invariants, you're either at L2 (use Domain Events for eventual consistency) or the contexts are drawn wrong.

### Mistake 4: Inventing aggregates without Knowledge anchor
Every Aggregate Root needs `[[CARD_ID]]` L1 anchor. If you can't find one, flag it.

## When to skip aggregates inside a context

For tiny contexts (1-2 stories at L1 boundary), it's OK to have 1 aggregate with 1 entity, where the entity IS the root. Don't manufacture nested entities just to fit DDD textbook examples.
