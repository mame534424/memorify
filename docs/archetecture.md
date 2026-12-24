# Memorify architecture

What we use, how it fits together, and what is still undecided. Written so that an agent starting cold is never guessing.

**Status labels.** Every choice carries one.

- **Decided**: agreed with the owner. Binding. Most have an ADR in `docs/adr/` or a term in `GLOSSARY.md`.
- **Proposed**: the recommended default. Follow it, and say so in the PR if you rely on it.
- **Open**: needs a decision or a fact check. Raise it with the owner. Do not pick silently.

Current phase: **0** (see `docs/BUILD-ORDER.md`). Last reviewed: 2026-12-23.

## 1. What Memorify is

A SaaS that reads a person's Telegram Saved Messages, turns each message into a structured **Item** (what to do with it, which subject it belongs to, any deadline), and reminds them before deadlines. Example: someone saves a scholarship post. Memorify classifies it, extracts "apply before March 15", creates a Google Calendar event, and sends a Telegram reminder a week, two days and one day before.

- **Owner:** Mohammed Abrar, solo developer, Computer Engineering student in Addis Ababa. Building to learn (ML, backend, CI/CD) and to show the work publicly (LinkedIn, X).
- **Audience:** Ethiopian and wider African users. Posts will mix English and Amharic.
- **Rollout:** invited testers first, then public after Phase 11. Public launch raises the security bar because the product holds Telegram login sessions.
- **Owner preferences that shape how agents work:** reasoning before implementation, strictly one phase at a time, plain-language explanations (the owner is learning by building).

## 2. Tech stack

| Layer | Choice | Status | Notes |
|---|---|---|---|
| Frontend | Next.js (React), TypeScript | Decided | Hosted on Vercel. Vercel root directory is `frontend/`. UI component library: Open (choose in Phase 1). Design skill: to be supplied by the owner. |
| Backend API | Python, FastAPI | Decided | Existing prototype code is being restructured in Phase 0. |
| ORM and migrations | SQLAlchemy, Alembic | Proposed | The prototype already uses SQLAlchemy. |
| Database | PostgreSQL with pgvector, on Supabase | Decided | One place for relational data and Embeddings. |
| File storage | Supabase Storage (S3-compatible) | Decided | Behind a `Storage` interface so Azure Blob stays possible. |
| Reading Saved Messages | Telethon (Telegram MTProto, user Session) | Decided | ADR 0001. Read-only. |
| Telegram bot | A BotFather bot | Decided | Verifies Telegram Login, sends reminders and questions. It cannot read Saved Messages. |
| Auth | Telegram Login Widget, own access token and rotating refresh token | Decided | No email or password. Google is only for Calendar. |
| Embeddings | A pre-trained multilingual sentence-embedding model, run locally on CPU | Decided (local) / Open (which model) | Pick the model in Phase 5 by testing on English and Amharic samples. |
| Deciders (ML) | Small models on Embeddings (kNN, logistic regression, small neural net), compared against TF-IDF with random forest and XGBoost | Decided (approach) | ADR 0002. Library choices Proposed: scikit-learn first, PyTorch only if needed. |
| Date extraction | A date-parsing library plus rules | Proposed | Not ML. A classifier cannot read a date out of text. |
| Background jobs | A worker process in its own container | Decided | Sync loop (Phase 3). Reminder scheduler (Phase 8): library Open. |
| Calendar | Google Calendar API, OAuth, one-way (Memorify writes) | Decided | Phase 9. |
| Containers | Docker, Docker Compose | Decided | |
| CI | GitHub Actions | Decided | See `docs/WORKFLOW.md`. |
| Frontend CD | Vercel Git integration | Proposed | Preview per PR, production from `main`. |
| Backend CD | GitHub Actions builds an image, pushes to GHCR, then runs `docker compose pull && up -d` on the VM | Proposed | How Actions reaches the VM (InstaBox CLI/API or SSH): Open. |
| Backend host | Open: the owner has an InstaBox account and is exploring Azure | Open | See section 9. Render was checked and does not fit. Local Docker Compose is the environment until this is settled. |
| Domain | Frontend at a `memorify` subdomain of the owner's domain | Decided | Exact domain and TLD: Open. |
| Code review | GitHub Copilot code review plus the owner | Decided | `.github/copilot-instructions.md` and the `code-review` skill. |
| Issue tracker | GitHub Issues | Proposed | Set up with `/setup-matt-pocock-skills`. |

## 3. System overview

```mermaid
flowchart LR
  U[User browser] --> FE[Next.js on Vercel]
  FE -->|/api requests| API[FastAPI API]
  subgraph VM[InstaBox machine - Docker Compose]
    API
    W[Sync worker - Telethon]
    N[Reminder scheduler - bot]
  end
  API --> DB[(Supabase Postgres + pgvector)]
  W --> DB
  N --> DB
  API --> ST[(Supabase Storage)]
  W -->|MTProto, read-only| TG[Telegram - Saved Messages]
  N -->|Bot API| TB[Telegram Bot API]
  API -->|verify login| TB
  API -->|one-way events| GC[Google Calendar]
```

## 4. Components

- **Frontend** (`frontend/`): login with the Telegram Login Widget, the Items list, Needs Review, Collections, a reading view, manual Item creation, uploads. Holds the access token in memory only.
- **API** (`backend/app/api`): thin routers. Logic lives in services.
- **Scanner Connection service**: logs a user in through Telethon (phone, code, optional 2FA password, or QR), checks it is the same Telegram account as the Telegram Login, stores the encrypted Session.
- **Sync worker** (`backend/app/workers`): runs Backfill once, then Sync every few minutes per connected user, from the Bookmark. Handles FloodWait. Runs the pipeline on each new Capture.
- **Pipeline** (`backend/app/services` and `backend/app/ml`): Capture to Item: normalise text, Embedding, Kind decider, Collection decider, date extraction, save.
- **Reminder scheduler and bot**: sends Telegram messages for due reminders, exactly once.
- **Calendar service**: creates and updates one Google event per confirmed deadline.
- **Storage**: signed upload and download URLs. Telegram media stays on Telegram.

## 5. Key flows

1. **Telegram Login.** The widget gives the browser a signed payload (Telegram id, name, username, `auth_date`, `hash`). The API recomputes the signature from the bot token, compares in constant time, and rejects stale `auth_date`. It then finds or creates the user by `telegram_id` and issues an access token (about 15 minutes) and a rotating refresh token (httpOnly cookie, stored hashed). Telegram Login only proves identity.
2. **Scanner Connection.** The user supplies a phone number, then the login code, then the 2FA password if set. The API checks the Telethon account id equals the logged-in user's `telegram_id`, then stores the encrypted Session. The user can revoke it in Memorify or in Telegram's Devices list.
3. **Backfill.** The user picks a start date (default: last 30 days). The worker reads Saved Messages oldest to newest in small batches, stores Captures, and moves the Bookmark after each stored Capture. It resumes after a crash.
4. **Sync.** Every few minutes, per connected user: fetch Saved Messages newer than the Bookmark. Polling, not a live connection.
5. **Classification.** Embed the text once. The Kind decider picks the Kind. The Collection decider picks a Collection or **None**. A date parser extracts any deadline. Low confidence puts the Item in **Needs Review**.
6. **Correction.** The user moves an Item, or assigns a None. The Item's `collection_source` becomes `user` and it becomes an Example. Undoing removes the Example, which is how the model unlearns.
7. **Reminders.** A confirmed deadline creates reminder rows (for example 7, 2 and 1 days before). The scheduler sends each once.
8. **Calendar.** A confirmed deadline creates or updates one Google event. Low-confidence deadlines are never sent to Calendar until the user confirms.
9. **Uploads.** The browser asks the API for a signed upload URL and uploads straight to the private bucket. Files are read back through short-lived signed URLs.

## 6. Data model

All user-owned tables carry `user_id`. Every query filters by it (Invariant I1).

| Table | Key columns | Notes |
|---|---|---|
| `users` | `id`, `telegram_id`, `name`, `timezone` | Timezone defaults to `Africa/Addis_Ababa`. |
| `refresh_tokens` | `id`, `user_id`, `token_hash`, `expires_at`, `revoked_at` | Rotated on use. Reuse of an old token revokes the family. |
| `scanner_connections` | `id`, `user_id`, `encrypted_session`, `bookmark_message_id`, `backfill_from`, `status`, `last_synced_at` | Session encrypted at rest. |
| `captures` | `id`, `user_id`, `telegram_message_id`, `raw_text`, `raw_meta` | Immutable. Unique on `(user_id, telegram_message_id)`. |
| `collections` | `id`, `user_id`, `name`, `description`, `description_embedding` | Created by users only. |
| `items` | `id`, `user_id`, `capture_id` (nullable), `collection_id` (nullable), `kind`, `collection_source`, `body`, `url`, `deadline_at`, `status`, `embedding`, confidence fields | `kind`: Deadline, Reading, Quote, Link, Video. `collection_source`: `model` or `user`. `status`: `needs_review` or `confirmed`. A null `capture_id` means a Manual Item. A null `collection_id` means None. |
| `attachments` | `id`, `item_id`, `storage`, `file_ref`, `mime_type` | `storage`: `telegram` (reference plus thumbnail) or `bucket`. |
| `reminders` | `id`, `item_id`, `remind_at`, `sent_at` | `sent_at` set once. |
| `calendar_connections`, `calendar_events` | Designed in Phase 9 | Encrypted tokens. One event per Item. |

Embedding dimension depends on the chosen model. Each vector's model name and version is recorded (Invariant I11).

## 7. Machine learning design (ADR 0002)

- **Layer 1, the reader:** a shared pre-trained embedding model. It turns text into an Embedding once. Not trained by us.
- **Layer 2, the deciders:**
  - **Kind decider**, one for everyone. Trained once on about 200 to 300 hand-labelled Saved Messages from the owner. Candidates: kNN, logistic regression, small neural net on Embeddings, compared with TF-IDF plus random forest and XGBoost. The winner is saved as a versioned file loaded at startup.
  - **Collection decider**, one small model per user. Day one: compare an Item's Embedding with each Collection's description Embedding. After a few Examples: vote among nearest Examples. If the best match is below the **Cutoff**, the result is **None**. The AI never creates a Collection.
- **Unlearning:** removing an Example (or changing the Item's Collection) changes the decider immediately.
- **Evaluation:** held-out set, accuracy and macro-F1, None precision and recall, latency, memory. Results are committed as a report. Datasets are not committed (Invariant I7).
- **Baseline to beat:** keyword rules. An LLM zero-shot run is a comparison only.
- **Open:** which embedding model handles Amharic and mixed text well enough. Decide by measurement in Phase 5.

## 8. Security and privacy

The product holds credentials that reach a user's whole Telegram account, so the Invariants in `AGENTS.md` (I1 to I14) are the contract. Highlights: Sessions and OAuth tokens encrypted at rest and never logged; read-only scanner limited to Saved Messages; per-user filtering everywhere; local AI only; no personal text in the repo; private buckets with signed URLs; refresh token in an httpOnly cookie; a delete-my-data path (Phase 11). Opening to the public requires the Phase 11 security review.

## 9. Environments and deployment

**Local:** Docker Compose runs `api`, `worker` and a Postgres container with the pgvector extension. The frontend runs with `npm run dev`. Telegram Login needs a public HTTPS URL, so local testing uses a tunnel.

**Frontend production:** Vercel, from `frontend/`, on a `memorify` subdomain of the owner's domain (HTTPS automatic).

**Backend production (host Open):** Docker Compose with `api` and `worker` containers on a VM. The database is Supabase, so the machine holds no state (ADR 0004), and the host can change without a migration. Phases 0 to 3 run entirely on local Docker Compose, so the host decision does not block them.

**Choosing the host.** A host must pass every line of this scorecard. `infra/host-check.sh` tests the first four automatically.

1. Docker and Docker Compose run.
2. Outbound access works to Telegram (including the raw MTProto connection), Supabase, Google APIs, the container registry, PyPI and the embedding-model download host.
3. At least 4 GiB RAM.
4. Enough disk for images plus the embedding model (20 GiB is tight; prune old images).
5. Always on: the machine keeps running when nobody is connected (Sync and reminders depend on it).
6. Public HTTPS reaches the `api` container, through the owner's domain (Plan A) or the Next.js forwarding (Plan B).
7. GitHub Actions can run a deploy on it (SSH, or the provider's CLI or API).
8. The cost fits the available credit until launch, and the provider's terms allow the use.

Candidates checked so far:

- **InstaBox** (owner has an account): see the known facts below. Risks R1 to R6 apply.
- **Azure for Students VM** (owner exploring): a small VM is usually a free-tier offer, and the credit for larger sizes is limited, so check sizes against line 3 and cost against line 8. The offer's terms describe education, non-commercial and demonstration use, so re-read them before a public launch. Azure Container Registry may replace GHCR. A VM has full outbound access by default and a public IP, which suits Plan A.
- **Render**: does not fit. Free web services spin down after 15 minutes without traffic, there is no free background-worker type, and the Sync worker is a worker. Paid instances stay on but cost per service each month.

**What is known about InstaBox** (from the owner's dashboard and third-party documentation; verify against InstaBox's own docs and plan page):

- Firecracker Linux machines, Debian 13 on amd64, root access, Docker available, persistent `/data` disk.
- The owner's plan shows one machine of 4 vCPU, 8 GiB RAM and 20 GiB disk.
- A per-machine outbound network policy limits which domains the machine may reach.
- Pause, resume and snapshots exist.

**Open risks. Resolve each before depending on it:**

- **R1 Always-on.** Sync and Reminders need the backend running 24/7. Third-party documentation says the free plan has a maximum run time of two hours, and idle machines pause, with keep-awake unavailable on free. Check the owner's plan. If it cannot stay awake, either upgrade or host elsewhere. ADR 0004 keeps that move cheap.
- **R2 Outbound policy vs Telethon.** The machine may only reach allowed domains. Telethon connects to Telegram data-centre addresses, not ordinary web domains. Test in Phase 2 with an open outbound policy first, then try to narrow it.
- **R3 Custom domain.** It is unknown whether InstaBox maps a custom domain to a published port. Plan A: map `api.<subdomain>` to the machine if supported. Plan B (default): the browser only calls the Vercel domain, and Next.js rewrites `/api/*` to the InstaBox URL, so cookies and CORS stay same-origin. Plan C: a Cloudflare Tunnel.
- **R4 Disk.** 20 GiB must hold Docker images and the embedding model. Use a CPU-only runtime and prune old images.
- **R5 One machine.** No separate staging backend. Staging is local Docker Compose until this changes.
- **R6 Deploy path.** How GitHub Actions runs commands on the machine (InstaBox CLI or API, or SSH) is Open.

## 10. CI/CD

See `docs/WORKFLOW.md` for branches, gates and the pipeline.

## 11. Repository layout

```
memorify/
├── .github/
│   ├── workflows/           CI and deploy workflows
│   ├── instructions/        optional path-specific Copilot instructions
│   ├── skills/code-review/  review skill used by Copilot
│   ├── copilot-instructions.md
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── dependabot.yml
├── AGENTS.md
├── GLOSSARY.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── BUILD-ORDER.md
│   ├── WORKFLOW.md
│   ├── adr/
│   ├── agents/              written by /setup-matt-pocock-skills
│   └── specs/
├── backend/
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── migrations/
│   ├── app/
│   │   ├── main.py  config.py  db.py
│   │   ├── api/         routers (auth, items, collections, connections, uploads)
│   │   ├── services/    login, scanner, items, reminders, calendar
│   │   ├── models/      SQLAlchemy models
│   │   ├── schemas/     Pydantic schemas
│   │   ├── workers/     sync worker, reminder scheduler
│   │   ├── ml/          embedder, kind decider, collection decider
│   │   └── storage/     Storage interface and Supabase implementation
│   └── tests/
├── frontend/            Next.js app (app router, lib/api client, components)
├── ml/                  experiments and evaluation notebooks (not shipped; no datasets)
├── infra/               compose files, deploy scripts
└── .env.example
```

## 12. Decision register

| Ref | Decision | Status |
|---|---|---|
| ADR 0001 | Read Saved Messages with Telethon | Decided |
| ADR 0002 | Embeddings plus small deciders, not an LLM | Decided |
| ADR 0003 | Captures and Items are separate tables | Decided |
| ADR 0004 | Backend stays stateless; all state in Supabase | Proposed |
| Glossary | Kind and Collection are separate axes; Collections are user-created only | Decided |
| Rollout | Invited testers first, public after Phase 11 | Decided |
| Repo | One monorepo with `backend/` and `frontend/` | Proposed |
| Deploy approval | Manual approval before backend production deploys at first | Proposed |

## 13. Not building in v1

Live Telegram connections instead of polling. Playing Telegram videos inside the web app. AI-created Collections. Two-way Calendar sync. Hosted LLM calls on user text. Per-user model training from scratch. Reading groups or channels (Saved Messages first; channels are a later extension).