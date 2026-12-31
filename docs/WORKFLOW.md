# Memorify workflow

How work moves from an idea to `main`. The rules come from `AGENTS.md`. CI gates and the deploy pipeline are added here when they are built.

## Branches

- `main` is production. `dev` is integration. Nobody pushes to either directly.
- Work branches come off `dev`: `feat/p<phase>-<name>`, `fix/<name>`, `chore/<name>`, `docs/<name>`, `ml/<name>`.

## Pull requests

- A work PR targets `dev` and is squash-merged.
- A release PR (`dev` to `main`) is merge-committed once the phase's "done when" in `docs/BUILD-ORDER.md` holds.
- Every PR links its issue (`Closes #n`) and uses the `pr` skill body: Summary, Evidence, Merge Danger.
- Before merging: tests pass, no Invariant in `AGENTS.md` is broken, docs and ADRs are current, Copilot's comments are resolved or answered.

## After a phase ships

1. Merge the release PR into `main`.
2. Update "Current phase" in `AGENTS.md` and `docs/ARCHITECTURE.md`.
3. Run `/retro`.

## Not set up yet

- CI (GitHub Actions running the backend tests on every PR).
- Branch protection on `main` and `dev`.
- Backend deploy (host is Open, see `docs/ARCHITECTURE.md` section 9).
