@AGENTS.md

# Claude instructions for AskJamie

Use the repository root [AGENTS.md](AGENTS.md) as the canonical project guide.
Do not recreate a second copy of the project architecture or current audit
state here.

When working in this repository:

- Read `AGENTS.md` before changing files.
- Inspect Git status first and preserve existing user changes.
- Keep edits small and localized. Ask before a large refactor or a change that
  affects sibling repositories.
- Do not invent credentials, secrets, product claims, or deployment guarantees.
- Use US English and do not add em dashes to new or edited content.
- Run the relevant validation commands from `AGENTS.md` after changes.
- Read `assets/docs/sister-site-sync.md` before changing the shared stylesheet
  or shared browser JavaScript.

Claude-specific behavior should be limited to how Claude plans, explains, and
reviews work. Repository facts belong in `AGENTS.md`.
