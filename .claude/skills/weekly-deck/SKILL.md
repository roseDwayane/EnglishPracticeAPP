---
name: weekly-deck
description: Build the user's weekly progress slide deck (.pptx) and matching speaker script (.md) from a markdown source. Triggers when the user says "build my weekly deck", "weekly slides", "週報 ppt", "/weekly-deck", "this week's deck", "build the deck for week N", or asks to scaffold / generate / update the recurring weekly progress presentation. Knows the project's directory convention (weekly/YYYY-MM-DD/deck.md → output/deck.pptx + output/speaker_script.md) and the Neural Indigo theme. Wraps tools/weekly_deck/build.js.
---

# Weekly Deck — slide deck + speaker script generator

## When to invoke

Trigger on ANY of:
- `/weekly-deck`, `weekly-deck`, "build my weekly deck", "build this week's slides"
- "weekly progress ppt", "週報 ppt", "本週 ppt", "本週投影片"
- "scaffold a deck for week 18", "open this week's deck folder", "generate slides for the lab meeting"
- After the user mentions wanting to summarize the week's progress / git log / changes into slides
- When they say "/loop weekly" or set up a recurring slide-build task

**Skip** for one-off custom decks (those use the `/pptx` skill); for paper-grade manuscripts (those use `/journal`); for non-presentation reports.

## Project convention

The project organizes weekly artifacts under `weekly/YYYY-MM-DD/`. Each weekly folder follows this layout:

```
weekly/2026-MM-DD/
├── notes.md             # raw notes / git-log / stand-up updates (optional, used as scratchpad)
├── deck.md              # the source — markdown with `# slide: <type>` directives
├── deck.zh.md           # optional: Chinese version of deck.md
└── output/
    ├── deck.pptx        # built artifact (with embedded speaker notes)
    └── speaker_script.md # standalone speaker script
```

The `deck.md` template lives at `tools/weekly_deck/deck.md.template`.
The build script is `tools/weekly_deck/build.js`.

## Slide types supported

The build script understands these `# slide: <type>` directives:

| type | layout |
|------|--------|
| `title` | dark cover slide (eyebrow + big title + amber rule + tagline + author/date) |
| `section` | dark section divider (eyebrow + huge title + lede paragraph) |
| `bullets` | light slide: title + subtitle + bulleted body |
| `two-column` | light slide: title + two side-by-side cards (use `::: column-left` / `::: column-right` blocks) |
| `table` | light slide: title + markdown-table |
| `stat` | light slide: huge number + label + caption |
| `closing` | dark closing slide (eyebrow + big title + tagline + thank-you) |

Each slide can include a `::: notes` ... `::: ` block — the contents become both PowerPoint speaker notes AND the standalone `speaker_script.md`.

## Workflow

### Case A: today's deck does not exist yet → scaffold

1. Determine today's date in the user's timezone, format `YYYY-MM-DD` (e.g. `2026-05-03`).
2. If `weekly/<date>/deck.md` does not exist:
   - Create folder `weekly/<date>/`.
   - Copy `tools/weekly_deck/deck.md.template` to `weekly/<date>/deck.md`.
   - Update the frontmatter: set `date:` to today, and `week:` to the ISO week number.
   - Also create an empty `weekly/<date>/notes.md` for the user's raw scratchpad.
3. Read the most recent week's `notes.md` and last 7 days of `git log --oneline` to suggest pre-filled bullets for the "What shipped" slide. Show the user the suggestions; do not auto-commit anything.
4. Hand control to the user: "I scaffolded `weekly/<date>/deck.md`. Edit the slide content, then say `build` and I'll generate the .pptx."

### Case B: deck.md exists → build

1. Run `node tools/weekly_deck/build.js weekly/<date>/deck.md`.
2. Verify both outputs exist:
   - `weekly/<date>/output/deck.pptx`
   - `weekly/<date>/output/speaker_script.md`
3. Convert the .pptx to a single PNG montage so the user can sanity-check layout (optional — only on user request, since it's slow).
4. Report:
   - file paths
   - slide count
   - any `⚠ unknown slide type` warnings from the build script (these signal a typo in `# slide: <type>`)

### Case C: rebuild after edit

If the user has edited `deck.md` and asks "rebuild", just re-run the build. Do not re-scaffold.

## Date detection

Use the user's local date. If the user explicitly asks for a different date or week ("rebuild last week's", "make one for next Monday"), respect that.

To find the most-recent existing weekly folder:
```bash
ls -1 weekly/ | sort | tail -1
```

## What this skill does NOT do

- It does not write the deck content for you. The user writes `deck.md`. You may *suggest* bullets based on git log + notes.md, but never silently overwrite the user's prose.
- It does not handle paper-grade manuscripts (use `/journal`).
- It does not handle one-off bespoke decks with custom layouts (use `/pptx`).
- It does not produce the broadsheet HTML or the canvas plate — those are milestone artifacts, not weekly.

## Theme

Neural Indigo on light slates. Calibri / Consolas. Defined in `tools/weekly_deck/theme.js`. Don't override the theme on a per-week basis — consistency across weeks is the point. If the user wants a different look, edit `theme.js` once.

## Reference

- Build script: `tools/weekly_deck/build.js`
- Theme module: `tools/weekly_deck/theme.js`
- Template: `tools/weekly_deck/deck.md.template`
- Past examples: `weekly/2026-04-26/` (the inaugural deck — used the legacy hand-coded `_built_with/pptx_build.js` for reference)
