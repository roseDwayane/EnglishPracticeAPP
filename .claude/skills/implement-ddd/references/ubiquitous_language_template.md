# Ubiquitous Language Template (L1+ only)

The 5-15 entry glossary that binds Bounded Context names, code identifiers, Knowledge cards, and team vocabulary into one canonical form. Load this in Phase D if your recommended level is L1 or L2.

Skip entirely if L0.

## Why this glossary exists

In a project with >5 user stories, the same domain noun starts appearing in:
- User story prose ("身為...我想要...匯出帳單")
- Code identifiers (`Invoice`, `BillingPeriod`)
- Knowledge cards (`[[F20_LEM_Pretraining_Data_Engineering]]`)
- Test fixtures and documentation

If everyone uses slightly different names, the codebase becomes impossible to navigate. The glossary is the single source of truth — when stories, code, and knowledge cards agree on one canonical name, ambiguity disappears.

## Format

A markdown table with 3 columns:

```markdown
| 術語 (Term) | 定義 (Definition, 繁中) | 引用來源 |
|---|---|---|
| EEGSegment | 一段固定長度的 EEG 訊號片段（256 Hz × 1 秒 × 64 通道） | [[F20_LEM_Pretraining_Data_Engineering]], `domain/eeg_segment.py` |
| PhonemeOnset | 語音音素之起始時間戳，精度 ≤ 30 ms | [[F22_LEM_Pretraining_Objective]] |
| Subject | Anonymized 受試者識別碼，跨資料集統一格式 `s{n}_{corpus}` | [[F23_LEM_Channel_Flexibility]] |
```

## Sourcing entries (where to draw vocabulary from)

In priority order:
1. **Knowledge cards** (`[[CARD_ID]]`) — first priority; these are the project's pre-existing vocabulary
2. **User story nouns** — collect noun phrases from `step1_user_stories.md` 身為/我想要/以便於 + Given-When-Then
3. **Onion module names** — from `step2_architecture_layers.md` § Domain / Application / Adapter / Framework
4. **External vocabulary** (only at L2 with Anti-Corruption Layer) — track external system terms with their internal mappings

Don't invent terms not found in any of these sources. That's the most common LLM failure mode.

## Entry count guidelines

| L level | Target entry count |
|---|---|
| L0 | (skip; no glossary at L0) |
| L1 | 5-15 entries |
| L2 | 15-30+ entries |

If you have <5 at L1, the project's vocabulary is probably under-extracted — re-scan user stories for nouns you missed.

If you have >30 at L2, consider splitting the glossary by context (one section per Bounded Context) to keep it scannable.

## Disambiguation rules

### Rule 1 — No synonyms in the same context
If `Trial` and `EEGSegment` mean the same thing in the same context, pick one canonical name and deprecate the other:

```markdown
| Trial | DEPRECATED — see `EEGSegment` | (history: appeared in early Story 3 draft) |
| EEGSegment | 一段固定長度的 EEG 訊號片段... | [[F20_*]] |
```

### Rule 2 — Same word, different contexts: disambiguate
If `Subject` means "受試者" in Pretraining but "信件主旨" in Notification, suffix with context:

```markdown
| Subject (Pretraining) | Anonymized 受試者識別碼 | [[F23_*]] |
| Subject (Notification) | 信件主旨欄位文字 | (Notification context) |
```

Or pick distinct canonical names: `EEGSubject` vs `MessageSubject`.

### Rule 3 — Knowledge card term wins over LLM rename
If a Knowledge card uses `EEGSegment` but the LLM keeps suggesting `BrainSignalChunk`, the Knowledge card wins. The LLM's intuition is often less anchored than the project's pre-existing vocabulary.

## Optional fields (when project warrants)

For L2 projects with cross-context complexity, extend the table:

```markdown
| 術語 | 定義 | 引用來源 | 別名/廢棄 | 跨語言 |
|---|---|---|---|---|
| EEGSegment | ... | [[F20_*]], `domain/eeg_segment.py` | Trial (廢棄) | en: EEGSegment / zh: EEG 片段 |
```

Don't add these columns at L1; they're noise for the smaller scale.

## Glossary as bidirectional source

After producing the glossary, downstream artifacts should be checked AGAINST it:

- `step3_ddd_model.md` Bounded Context descriptions → use canonical names
- Future `algo-code` (out of scope for /implement) — module names should match glossary entries
- Test fixtures (out of scope) — variable names should match glossary

If the glossary disagrees with a previously-written artifact, the previously-written artifact wins for this iteration (this is Step 3, not a refactor of Step 1/2), but flag the disagreement in `_unsupported_claims.md`:

```markdown
| 3 | Glossary vs. Step 1 Story 3 | "Trial" in Story 3 disagrees with canonical "EEGSegment" | naming-drift | 待 CP3 處置 |
```

## Common mistakes

### Inflating entry count to look thorough
Don't pad the glossary with terms that don't appear in stories/code. Each entry should be necessary.

### Definitions in English when繁中 was specified
Rule 6: definitions in 繁體中文. Term names can stay English (matching code identifiers).

### Missing source references
Every entry needs at least one source (Knowledge card OR Onion module). No-source entries are unverifiable.

### Adding implementation details to definitions
Bad: "EEGSegment — a `dataclasses.dataclass` with fields `data: np.ndarray, channels: list[str], sample_rate: int`"
Good: "EEGSegment — 一段固定長度的 EEG 訊號片段（256 Hz × 1 秒 × 64 通道）"

The glossary defines **what it is** (domain meaning), not **how it's implemented** (that's Step 2 / code).
