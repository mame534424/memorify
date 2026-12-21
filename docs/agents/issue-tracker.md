# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues. Use the `gh` CLI for all operations.

## Conventions

- **Create an issue**: `gh issue create --title "..." --body "..."`
- **Read an issue**: `gh issue view <number> --json number,title,body,labels,comments`
- **List issues**: `gh issue list --state open --json number,title,body,labels,comments`
- **Comment on an issue**: `gh issue comment <number> --body "..."`
- **Apply or remove labels**: `gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **Close an issue**: comment with the result, then `gh issue close <number>`
- **Create a sub-issue**: use `gh issue create --parent <parent> ...` when supported.
- **Add a blocker**: use `gh issue edit <child> --add-blocked-by <blocker>` when supported.

Infer the repository from `git remote -v`; `gh` will default to `mame534424/memorify` inside this clone.

**Pull requests as a triage surface: no.**

For a ticket or spec, create or read a GitHub issue in this repository.
