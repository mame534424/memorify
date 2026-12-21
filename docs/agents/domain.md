# Domain Docs

How the engineering skills should consume Memorify's domain documentation.

## Before exploring, read these

- `GLOSSARY.md` at the repository root, if it exists
- `GLOSSARY-MAP.md` at the repository root, if it exists
- `docs/adr/` for decisions that touch the area being changed

If these files do not exist, proceed silently. Do not create them upfront.

## File structure

Memorify uses a single-context layout:

```text
/
├── GLOSSARY.md
├── docs/adr/
└── backend/
```

Use the glossary's vocabulary when it exists. If an output contradicts an existing ADR, surface that conflict explicitly.
