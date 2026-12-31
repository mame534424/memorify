# Memorify: agent guide

Memorify reads a user's Telegram Saved Messages, turns each one into an **Item** (what to do with it, which subject it belongs to, any deadline), and reminds them before deadlines. It is a learning-and-portfolio SaaS built by one developer, so decisions are recorded and phases are small.

## Read first (fresh session)

1. This file.
2. `docs/ARCHITECTURE.md`: what we use, how it fits, and what is Decided, Proposed or Open. When this file and the architecture disagree, tell the owner.
3. `GLOSSARY.md`: the vocabulary. Use these terms exactly.
4. `docs/BUILD-ORDER.md`: find the current phase and its "done when".
5. `docs/WORKFLOW.md`: before opening a PR.
6. `docs/adr/`: when touching an area a decision covers.

## Status and scope

- Current phase: **1**. Update this line when a phase ships.
- The repository starts from a prototype (a FastAPI webhook for the Telegram Bot API with Gemini intent classification and unused `Task` and `Memory` models). Phase 0 restructures it. The intent classification, `Task` and `Memory` are retired.
- Work on the current phase only. A later-phase idea goes into a GitHub issue, not into code.
- Add no library, service or framework that `docs/ARCHITECTURE.md` does not list without the owner's approval. Follow Proposed choices by default and say so in the PR. Ask about Open ones.

## The owner and how to work with them

The owner is learning by building. Explain what you are about to do and why before you do it, in plain language, and define a technical term the first time it appears. Work step by step, one phase and one slice at a time. Say what you are unsure about.

## Stack at a glance

Next.js (React, TypeScript) on Vercel. FastAPI (Python) in Docker on an InstaBox machine. Supabase for Postgres with pgvector and for file storage. Telethon to read Saved Messages. A BotFather bot for login verification and notifications. Embeddings run locally; small deciders classify. Google Calendar one-way. GitHub Actions for CI. Status of every choice: `docs/ARCHITECTURE.md`.

## Branches, commits, PRs

Details and gates: `docs/WORKFLOW.md`.

- `main` is production and `dev` is integration. Nobody pushes to either directly.
- Work branches come off `dev`: `feat/p<phase>-<name>`, `fix/<name>`, `chore/<name>`, `docs/<name>`, `ml/<name>`.
- A work PR targets `dev` and is squash-merged. A release PR (`dev` to `main`) is merge-committed once the phase's done criteria hold.
- Every PR links its issue (`Closes #n`) and uses the `pr` skill body: Summary, Evidence, Merge Danger.

## Invariants

Every PR is checked against each one. Cite the number in reviews (for example "breaks I5").

- **I1 Authorization.** Every query on user data filters by the authenticated user's id. An endpoint that takes an id verifies the caller owns it.
- **I2 Secrets.** Telegram Sessions, the bot token, OAuth tokens and refresh tokens stay out of logs, responses, error messages and git. Sessions and OAuth tokens are encrypted at rest. Refresh tokens are stored hashed and rotated.
- **I3 Telegram Login.** Verify the signature (HMAC keyed from the bot token) with a constant-time comparison and reject a stale `auth_date`.
- **I4 Read-only scanner.** The Scanner Connection reads Saved Messages only. Code never sends, edits or deletes messages as the user.
- **I5 Immutable Captures.** A Capture is never updated after insert and is unique on `(user_id, telegram_message_id)`. The Bookmark advances only after the Capture is stored.
- **I6 User Corrections win.** Reprocessing never overwrites a Collection where `collection_source` is `user`.
- **I7 Personal text stays out of the repo.** Logs, fixtures and git hold synthetic data only. Labelled datasets live outside the repo (gitignored).
- **I8 Time.** Store UTC. Apply the user's timezone (default `Africa/Addis_Ababa`) only when parsing and displaying.
- **I9 Idempotent jobs.** A reminder is sent once. A retried Sync creates no duplicates. FloodWait waits, then resumes.
- **I10 Reversible migrations.** Every migration has a working downgrade and ships with the code that needs it. A destructive change is called out under Merge Danger.
- **I11 Local AI.** Embeddings and deciders run locally. User text goes to a hosted AI service only after an ADR allows it. Each stored vector records its embedding model name and version.
- **I12 Files.** Buckets are private, signed URLs are short-lived, object paths start with the user id, and uploads are checked for type and size.
- **I13 Frontend tokens.** The access token lives in memory. The refresh token lives in an httpOnly cookie. Nothing token-like goes in localStorage.
- **I14 Stateless backend.** The `api` and `worker` containers hold no state that cannot be rebuilt. Data and files live in Supabase (ADR 0004).

## Vocabulary

Capture, Item, Manual Item, Kind, Collection, None, Needs Review, Embedding, Decider, Example, Correction, Cutoff, Backfill, Sync, Bookmark, Telegram Login, Scanner Connection, Session, Attachment. The retired words are intent, category, group and classifiable: use the glossary term.

## Where things live

```
backend/app/   api/ (thin routers)  services/ (logic)  models/  schemas/  workers/  ml/  storage/
backend/tests/ migrations/
frontend/      Next.js app router; every API call goes through one client in lib/
ml/            experiments and evaluation notebooks (not shipped, no datasets)
infra/         compose files and deploy scripts
docs/          ARCHITECTURE, BUILD-ORDER, WORKFLOW, adr/, specs/, agents/
```

Full tree: `docs/ARCHITECTURE.md`. Update both when the structure changes.

## Conventions

- **Backend.** Async FastAPI. Routers stay thin and call services. Pydantic schemas are separate from SQLAlchemy models. One settings module reads all configuration from the environment. Put the Telegram client, the embedder, the deciders and storage behind small interfaces (`TelegramScanner`, `Embedder`, `KindDecider`, `CollectionDecider`, `Storage`) so tests use fakes and implementations can be swapped.
- **Frontend.** TypeScript strict. App router. Server components by default, client components only for interactivity. All API calls through `lib/`. Handle loading, empty and error states. Design: use the design skill the owner supplies (not installed yet) and the component library chosen in Phase 1.
- **Docker.** Small images, non-root user, a health check. Compose for local development. The same images run in production.
- **Configuration.** Every variable is listed in `.env.example` with a fake value. Never commit `.env`.
- **Tests.** Write the test first (`tdd` skill) for auth, date parsing, the deciders, and anything an Invariant covers. Every fixed bug gets a regression test. Use synthetic data.
- **Commands.** They live in `backend/pyproject.toml` and `frontend/package.json`. CI runs the same ones.
- **Decisions.** A decision that is hard to reverse gets an ADR (`domain-modeling` skill). New terms go in `GLOSSARY.md` as they are settled.

## Definition of done for a PR

- The slice matches its issue and the current phase, with nothing extra.
- Tests cover the behaviour, and CI is green.
- No Invariant is broken.
- `GLOSSARY.md`, `docs/ARCHITECTURE.md` and ADRs are current.
- The PR body has Summary, Evidence and Merge Danger.
- Copilot's comments are resolved or answered.

## Skills

A skill is a typed command (for example `/to-spec`) that runs a ready-made procedure. This repo uses a small set on purpose.

The main flow, in order:

`/grill-with-docs` (sharpen an idea) then `/to-spec` then `/to-tickets` then `/implement` (one ticket at a time; it runs `/tdd` and `/code-review` itself) then `/pr` then `/retro` (after a phase).

Also installed: `/ask-matt` (which skill fits?), `/wait-what` (re-explain simply), `/diagnosing-bugs`, `/setup-matt-pocock-skills` (once), and `/grilling` and `/domain-modeling` (used by the others).

Parked until a phase needs them: `/improve-codebase-architecture`, `/research`, `/wizard`, `/prototype`, `/handoff`, `/teach`. Copilot's PR reviews use the copy of `code-review` in `.github/skills/`.

## Ask the owner before

Choosing anything marked Open. Adding a dependency or service. Touching an Invariant. Making a destructive migration. Deploying to production. Opening the app to people beyond invited testers.