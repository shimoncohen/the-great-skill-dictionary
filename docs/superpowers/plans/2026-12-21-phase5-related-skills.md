# Phase 5: related skills and a graph

**Goal:** a user or agent looking at one skill sees what goes well with it, what it can be swapped for, what it
replaces and what it needs. Design: [skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 5.

**First questions**
- **Already exists:** the `relations` field added for the duplicate check (`scripts/catalog.py` `validate_relations`,
  `scripts/duplicates.py` `relation_problems`) already holds typed, reasoned links and is listed in `index.json`.
  This phase widens its kinds instead of adding a second field. GitHub renders Mermaid in Markdown, so the graph
  needs no tool.
- **Better way:** the README tables already have 10 columns, so related skills go in each skill's line in the tag
  files, where agents read, instead of a new column. One graph of the whole catalog stops being readable long before
  thousands of skills, so `docs/graph.md` draws one small graph per category.
- **Missing:** `complements` meant both "use together" and "pick one", so it splits into `pairs_with` and
  `alternative_to`. Relations are declared on one side, so every view shows both directions. Existing skills have
  almost no relations yet: candidates come from shared tags and are approved by the maintainer before they are
  written.

## Tasks

1. Kinds become `pairs_with`, `alternative_to`, `replaces` (other skill archived) and `requires`; the three
   `complements` entries move to the new kinds. The similarity check stays blocking and its message suggests
   `alternative_to` first, with a reason saying how the two differ.
2. Tag file lines add "Goes well with", "Alternatives", "Replaces", "Replaced by", "Requires" and "Required by",
   both directions, from every file's relations.
3. `generate` writes `docs/graph.md`: one Mermaid graph per category with relations, edges labelled by kind.
4. `scripts/related.py <name>` suggests skills sharing tags with one skill and not yet related to it. Submission
   PRs get its output as a comment that does not block.
5. Relations for the existing skills, from a candidate list the maintainer approves.
6. Docs: a new `docs/relations.md`, `docs/duplicates.md`, the README, `docs/search.md`, CONTRIBUTING, the design spec. Tests for each part.

## Checks

- Unit tests, `generate --check`, the duplicate check and actionlint pass.
- `docs/graph.md` renders on GitHub (checked on the branch).
