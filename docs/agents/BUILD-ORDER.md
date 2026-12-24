# Memorify build order

Each phase is small, testable on its own, and must be finished ("done when") before the next one starts. Nothing in a later phase is built early.

| # | Phase | Build | Done when | What you learn |
|---|---|---|---|---|
| 0 | Skeleton | Restructure the existing FastAPI backend, Supabase Postgres with pgvector, migrations, config, remove the old intent/Task/Memory code | App starts, migrations run, a health endpoint answers | Project structure, migrations, pgvector setup |
| 1 | Telegram Login and tokens | BotFather bot, domain setup, login page with the Telegram Login Widget, signature check on the backend, `users` table, access and refresh tokens, `/me` | You log in with Telegram, see your profile, the token refreshes, logout revokes it | Signature verification, token rotation |
| 2 | Scanner Connection | Telethon login (phone, code, 2FA), same-account check, encrypted Session, revoke | The backend prints your last 10 Saved Messages, the Session is stored encrypted, revoke deletes it | MTProto, secrets handling, encryption |
| 3 | Captures | Backfill from a chosen date with a Bookmark, FloodWait handling, the polling Sync worker | Captures fill the table, a new saved message appears within minutes, a restart creates no duplicates | Resumable jobs, background workers, rate limits |
| 4 | Items and the web list | Create Items from Captures with defaults, date parsing for deadlines, Manual Items (text, deadline, link), a web page listing Items | You can see, create and edit Items in the web app | Parsing dates and time zones, CRUD with per-user authorization |
| 5 | Embeddings and search | Local embedding model, Embeddings stored on Items, search-by-meaning endpoint | Searching "funded study abroad" finds a scholarship post | Embeddings, vector search, pgvector |
| 6 | Kind decider | Label about 300 of your messages, train kNN / logistic regression / small neural net, compare with TF-IDF + random forest and XGBoost, load the winner | A results table with accuracy, and Kind is set automatically | Supervised learning, evaluation, model comparison |
| 7 | Collections and Collection decider | Collections CRUD, description Embedding, decider with a Cutoff and None, Needs Review list, Corrections, unlearning | A "Football stats" Collection picks up football posts, other posts stay None, undoing a move works | Few-shot learning, thresholds, human-in-the-loop |
| 8 | Reminders | Scheduler, reminder rows, Telegram bot messages | A deadline Item sends reminders at 7, 2 and 1 days before | Schedulers, idempotent jobs |
| 9 | Google Calendar | OAuth connect, one-way event creation and updates | A confirmed deadline appears in Google Calendar and updates when edited | OAuth, token refresh |
| 10 | Attachments | Supabase Storage, signed uploads, Telegram thumbnails and references, viewer | Upload an image in the web app, see a Telegram video card with its thumbnail | Signed URLs, object storage |
| 11 | Reader, hardening, launch | Reading view, mark as read, delete-my-data, security review, deployment, README, demo | Safe to invite testers, then open to the public | Deployment, security checks, writing about your work |

## Notes

- Start labelling data during Phase 3, as soon as Captures exist, so it is ready for Phase 6.
- Rollout: invite-only testers after Phase 8, public only after Phase 11.
