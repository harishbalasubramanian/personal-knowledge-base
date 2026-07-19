# Style Guide

Personal coding style preferences for this project.

---

## Core Philosophy

**Maintainability first.** Code is read far more than it's written. Every decision should optimize for the next person reading it — including future-you.

---

## Code Style

- **Explicit over terse.** Use longer, clearer variable names over short abbreviations. `filesByExtension` beats `fbx`.
- **Don't one-liner logic that earns a few clear lines.** If the intent isn't immediately obvious, break it out.
- **Flat over nested where reasonable.** Early returns, guard clauses. Avoid deeply indented logic trees.
- **Small, focused functions.** If you need to scroll to understand what a function does, it's too big.

## Comments

- **Lean and purposeful.** No block comments restating what the code does.
- **Comments add context the code can't.** Why a decision was made, a non-obvious constraint, a gotcha — not "this loops over the list."
- **Single tight sentence is almost always enough.** Avoid multi-line comment blocks.
- Write as if the reader is smart but new to this specific code path.

## File & Module Structure

- **Small files over large ones.** Split by responsibility, not by arbitrary line count. A 50-line file is fine.
- **Co-locate what changes together.** Don't scatter related logic across the repo to satisfy a rigid folder convention.
- **Prefer named exports over default exports** in TypeScript/JS for easier refactoring and search.

## TypeScript Specifics

- **Type everything at module boundaries** (function params, return types, API response shapes). Internals can lean on inference.
- **Avoid `any`.** Use `unknown` and narrow it, or define the type properly.
- **Keep types close to where they're used.** A `types/` directory is fine for shared contracts; don't put one-off types there.

## Git Hygiene

- **Each PR is independently reviewable and mergeable.** No PR should leave the app in a broken state.
- **Commit messages describe intent, not mechanics.** "Add cache invalidation on refresh" not "update cache.ts".
- **PRs build in strict dependency order** — later PRs assume earlier ones are merged.

---

*Last updated: 2026-07-18*
