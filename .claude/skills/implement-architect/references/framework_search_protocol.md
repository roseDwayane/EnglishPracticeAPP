# Framework Search Protocol

The WebSearch protocol Phase A uses to find and verify candidate frameworks.

## Step 1 — Search

For each candidate framework name (from `framework_signals.md` or `framework_signals.local.md`), run WebSearch with templates in this priority order:

1. `{framework} project structure best practices 2025`
2. `{framework} clean architecture` OR `{framework} onion architecture`
3. `{framework} cookiecutter template official`
4. `{framework} github stars` (last resort, if 1-3 yield nothing)

Stop searching as soon as you have:
- A real GitHub repo URL or official docs URL
- Some signal about the project's recommended folder structure

## Step 2 — Reality check (anti-hallucination, Rule 5)

For each URL you intend to cite in `step2_framework_survey.md`:

1. Run **WebFetch** on the URL itself (not a derived URL).
2. Verify the page loads — if you get a 404 / parked-domain / generic-error page, **drop the framework**.
3. Look for an explicit "last commit" date or release timestamp visible on the page. The 12-month rule:
   - If the latest visible commit / release is **within the past 12 months** → keep
   - If older → drop (dead project)
   - If you can't tell → search for `{framework} latest release` and use WebFetch to confirm

**Never** cite a URL you didn't fetch. **Never** cite a URL you can't verify is alive. Phantom URLs are the #1 failure mode this protocol prevents.

## Step 3 — Score for "primary" choice

Among the verified frameworks, pick one as **primary** based on a quick triage:

| Factor | Weight |
|---|---|
| Recent commit activity (months since last commit) | high |
| Stars (community adoption signal) | medium |
| Fit to hypothesis domain (per Knowledge anchors) | high |
| Production-readiness vs. research toy | high |
| Documentation quality of the project-structure pages | medium |

You don't need to formally score — just write the reasoning in `step2_framework_survey.md` § 選為 primary 之理由.

## Step 4 — When everything fails (fallback to Phase A6)

If after all this work you have **zero** verified frameworks:

1. Write `step2_framework_survey.md` with the 繁中 warning header (per SKILL.md Phase A6)
2. List the keywords you tried in the survey body
3. List the frameworks you attempted, with the reason each was dropped (URL dead / repo stale / not actually a framework)
4. Set `step2_framework_fallback: true` in session JSON
5. Proceed to Phase B but flag `step2_architecture_layers.md` with the same warning at the top — downstream reviewers need to know the design lacks framework anchoring

**Do not** invent a framework to fill the survey. The whole point of Rule 5 is that fabricated frameworks corrupt the entire downstream `algo-code` step.

## Common pitfalls

- **Citing trending blog posts as canonical structure**: a Medium article is opinion, not the framework's official recommendation. Prefer the framework's own docs / cookiecutter template / official examples repo.
- **Conflating wrapper libraries with the framework itself**: `transformers` is canonical; `transformers-extras` is a wrapper. Cite the canonical one.
- **Stopping at the first promising URL**: spend 2-3 WebSearches per candidate to triangulate the structure recommendation. Project structure varies more than people expect.
- **Trusting cached URLs**: prompt-cached URLs may be stale. Always WebFetch fresh.
