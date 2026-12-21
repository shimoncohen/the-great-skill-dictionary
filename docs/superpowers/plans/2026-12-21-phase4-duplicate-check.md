# Phase 4: blocking duplicate check

**Goal:** a PR that adds a skill already in the catalog, or one that looks like it, fails CI until it says why both
belong. Design: [skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 4.

**First questions**
- **Already exists:** scikit-learn's `TfidfVectorizer` and cosine similarity do the scoring, but the repo is
  stdlib-only and the scoring is about 15 lines; `find.py` already turns a skill into weighted words
  (`find.document`), so the check reuses it. The skills CLI and skills.sh have no duplicate check for a curated list.
- **Better way:** the spec's 0.9 block and 0.6 warning would have caught none of three real copies tried against the
  catalog (0.55 to 0.77), so one blocking limit at 0.5 replaces both. Relations live in the skill files, so a
  declared pair stays cleared without a per-PR flag. A shared `source` is the exact-duplicate key; `repo.url` is not,
  because four obra/superpowers skills share it.
- **Missing:** a skill submitted through an issue has no way to declare a relation. The bot still opens the PR, CI on
  it fails, and the bot comments the message on the issue; the maintainer adds the relation at review.

## Tasks

1. `catalog.py`: optional `relations` list (skill, `complements` or `replaces`, reason), saved after `source` and
   copied to `index.json`.
2. `scripts/duplicates.py`: shared `source`, undeclared pairs at 0.5 or more, unknown or self targets, and `replaces`
   on a skill that is not `archived`. Each failure says what to change.
3. Declare the three existing pairs above 0.5 as `complements`.
4. CI step on every PR; the submission workflow comments the output on the issue.
5. Tests for each failure, the limit itself, either-side declarations, and the real catalog passing.
6. Docs: `docs/duplicates.md`, CONTRIBUTING rule 12, `docs/search.md`, the design spec.

## Checks

- Unit tests, `generate --check` and `duplicates.py` pass on the catalog.
- A copied skill added to a scratch catalog makes `duplicates.py` fail with the fix message.
