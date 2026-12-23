---
name: code-review
description: "Review a Memorify pull request on two separate axes: Standards (AGENTS.md Invariants, GLOSSARY.md, ADRs, smell baseline) and Spec (the issue or BUILD-ORDER phase it implements). Use for every pull request review."
---

<!-- Adapted from the `code-review` skill in mattpocock/skills (MIT License, Copyright (c) 2026 Matt Pocock). Changed for GitHub pull-request review: the fixed point is the PR base, nothing can be asked of the author, and Memorify's Invariants and phase scope are added. -->

Review the pull request on two axes and report them separately:

- **Standards**: does the change follow this repo's documented rules?
- **Spec**: does the change do what its issue or phase asked, and no more?

A change can pass one axis and fail the other, so the axes stay apart: never merge or re-rank findings across them.

When something needed is missing, say so in the review. There is no one to ask.

## 1. Pin the diff

The fixed point is the PR's base branch (`dev` for a work PR, `main` for a release PR). Review `base...head` and the commits in it. Done when the base resolves and the diff is non-empty.

## 2. Find the spec

Take the first match:

1. An issue referenced in the PR body or commits (`Closes #n`).
2. A file under `docs/specs/` named like the branch.
3. The phase row in `docs/BUILD-ORDER.md` that the branch name (`feat/p<phase>-...`) points to.

With no match, the Spec axis reports "no spec available".

## 3. Collect the standards

Read `AGENTS.md`, `GLOSSARY.md`, `docs/adr/`, `.github/instructions/`, and `CODING_STANDARDS.md` or `CONTRIBUTING.md` if present. A documented rule beats the smell baseline below.

## 4. Standards axis

**Every Invariant in `AGENTS.md` (I1 to I14) is checked against the diff.** A breach is a hard finding: quote the hunk, cite the Invariant number, and say how to fix it.

Then apply the smell baseline. Each smell is a judgement call, labelled "possible ...", never a hard violation. Skip anything ruff, eslint or tsc already enforces.

- **Mysterious Name**: a name that does not reveal what it does or holds. Rename it.
- **Duplicated Code**: the same logic shape in more than one place in the change. Extract it.
- **Feature Envy**: a method that uses another object's data more than its own. Move it.
- **Data Clumps**: the same few fields or parameters travel together. Bundle them into one type.
- **Primitive Obsession**: a string or number standing in for a domain concept. Give it a small type.
- **Repeated Switches**: the same `if`-cascade on one type recurs. Use polymorphism or one shared map.
- **Shotgun Surgery**: one logical change forces scattered edits. Gather what changes together.
- **Divergent Change**: one module is edited for several unrelated reasons. Split it.
- **Speculative Generality**: abstraction the spec does not need. Inline it back.
- **Message Chains**: long `a.b().c().d()` navigation. Hide the walk behind one method.
- **Middle Man**: a class or function that only delegates. Call the real target.
- **Refused Bequest**: a subclass that ignores most of what it inherits. Use composition.

Also check vocabulary: `GLOSSARY.md` terms are used and the retired words (intent, category, group) do not name Memorify concepts.

## 5. Spec axis

Quote the spec line for every finding.

- Requirements the spec asked for that are missing or partial.
- Behaviour in the diff that was not asked for. Work belonging to a later phase in `docs/BUILD-ORDER.md` counts as scope creep.
- Requirements that look implemented but look wrong.
- The PR body carries Evidence for any behaviour change, and a Merge Danger section.

## 6. Report

Use two headings, `## Standards` and `## Spec`. Label each finding **Blocker**, **Should fix** or **Nit**. End each axis with one line: the count of findings and the worst one in that axis.