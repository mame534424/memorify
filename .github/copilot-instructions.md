# Copilot instructions: Memorify

Memorify reads a user's Telegram Saved Messages, sorts them into Items, and reminds them of deadlines. Backend: Python, FastAPI, Telethon, Postgres with pgvector. Frontend: Next.js. Vocabulary: `GLOSSARY.md`. Rules: `AGENTS.md`.

## Code review

Review every pull request with the `code-review` skill in `.github/skills/code-review/`. Report Standards and Spec findings under separate headings.

Spend the most words on the first item and the fewest on the last:

1. Security and privacy: the Invariants in `AGENTS.md` (ownership checks, secrets, Telegram Login signature, read-only scanner).
2. Data integrity: immutable Captures, idempotent jobs, reversible migrations, user Corrections never overwritten.
3. Correctness: time zones, FloodWait, None and Cutoff behaviour in the deciders, error paths.
4. Maintainability: naming, duplication, tests that cover the change.

Label each finding **Blocker** (breaks an Invariant, leaks or loses data), **Should fix**, or **Nit**. Cite the Invariant number when one applies.

Leave formatting, import order and type errors to ruff, eslint and tsc, which CI enforces.

Use the `GLOSSARY.md` terms (Capture, Item, Kind, Collection). Point out the retired words intent, category and group when they name these concepts.

A work PR targets `dev`. Only a release PR from `dev` targets `main`. When a PR changes a migration, authentication or the storage layout, ask whether an ADR in `docs/adr/` records the decision.

A behaviour change needs evidence in the PR body: a test, output or screenshot.