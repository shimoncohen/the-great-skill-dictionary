# Skill catalog: data files, tags, search, duplicate check and related skills

- [TLDR](#tldr)
- [First questions](#first-questions)
- [Decisions](#decisions)
- [Phases](#phases)
  - [1. One JSON file per skill](#1-one-json-file-per-skill)
  - [2. Tags and more categories](#2-tags-and-more-categories)
  - [3. Search for agents and people](#3-search-for-agents-and-people)
  - [4. Duplicate check in CI](#4-duplicate-check-in-ci)
  - [5. Related skills and a graph](#5-related-skills-and-a-graph)
  - [6. Later](#6-later)
- [Changes to the original design](#changes-to-the-original-design)
- [Open questions](#open-questions)

## TLDR

The README tables become generated output. Each skill lives in `skills/<name>.json` with its existing fields
(category, trigger, agents, cost, maturity, license, last edit, repo) plus, in later phases, tags and related skills.
That one change makes the rest cheap: a machine-readable index for agents, a tag vocabulary checked in CI, a blocking
duplicate check on PRs, and a graph of related skills.

Install and broad search reuse Vercel's skills CLI and skills.sh instead of building our own. Each phase is
its own PR.

## First questions

**First questions**
- **Already exists:** Vercel's `skills` CLI installs skills from any GitHub repo (`npx skills add owner/repo --skill
  name`) and searches the skills.sh index (`npx skills find`); its `find-skills` skill teaches agents to use it.
  skills.sh exposes install counts (`/api/search`) and five security audits per skill (`/api/v1/skills/audit/...`),
  both used by the CLI but undocumented. Awesome-lists and registries (listed in the README) curate but have no
  per-skill grading, tags or duplicate checks. Nothing found combines curation, grading, tags and a duplicate gate, so
  the catalog stays; install and broad search are delegated to the CLI.
- **Better way:** Keep the stdlib-only Python and unittest setup the repo already has. TF-IDF and `difflib` cover
  duplicate and tag matching without scikit-learn or an LLM judge. Mermaid in a markdown file renders a graph on GitHub
  with no site to host.
- **Missing:** an Install column and a bundled search skill (phase 3), handling of superseded skills (phase 4), and
  closing the stale submission PR and test issue from July.

## Decisions

| Question | Decision |
| --- | --- |
| Where skill data lives | One JSON file per skill under `skills/`; README tables are generated from them. |
| Tags | A fixed vocabulary in `tags.json`, grown on purpose in the PR that needs a new tag. CI suggests the closest existing tag. Not GitHub issue labels. |
| Duplicates | Blocking: CI fails on an exact name or URL match, and on a likely duplicate (similarity ≥ 0.9) unless the PR states it complements or replaces the existing skill, with a one-sentence reason. Thresholds start at 0.9 and 0.6 and get tuned on real data. |
| Search surface | `index.json`, `llms.txt`, a `find` command and a bundled skill. No hosted site or MCP server for now. |
| Grading | The Maturity column stays as is. |
| skills.sh | Linked, not called: each skill with a `SKILL.md` links to its skills.sh page, which shows live installs and security audits. Stored install counts changed one of 78 test searches, so they were not worth a monthly sweep. |

## Phases

### 1. One JSON file per skill

`scripts/catalog.py` loads, validates, saves and renders skill files. `dictionary.py add` writes a skill file and
regenerates the tables; `remeasure` updates the files; `generate` rewrites the tables and `generate --check` runs in
CI. `.github/skill-sources.json` goes away: each file carries its own `source`.

Rendering today's 25 skills reproduces the current README byte for byte. Skill names now follow the Agent Skills rule
(lowercase letters, digits, single hyphens), because the name becomes a file name.

### 2. Tags and more categories

`tags.json` holds the vocabulary; each skill gets as many tags as fit it (at least one). New categories for spread. CI fails on an unknown tag and
names the closest one (`difflib`). The submission issue form gains a tags field.

### 3. Search for agents and people

`index.json` (generated) and `llms.txt` give agents one file to read. `scripts/find.py "<use case>"` ranks by BM25
over name, description and tags, then by maturity, portability and cost; it is its own script because
`dictionary.py` is already past the size limit. A bundled `skills/find-in-dictionary/SKILL.md` searches the catalog
first and hands off to `npx skills find` and `npx skills add` for the rest. The README gains an Install column.

A second PR links each skill to its skills.sh page for installs and security audits.

### 4. Duplicate check in CI

A PR that adds a skill is compared with every existing one (TF-IDF over name, description and tags). The skill file
gains a `relation` field (`new`, `complements`, `replaces`) with a reason; `replaces` marks the old skill superseded.

### 5. Related skills and a graph

Typed links between skills: `pairs_with`, `alternative_to`, `superseded_by`, `requires`. The README shows a "Goes well
with" column; `docs/graph.md` draws the graph in Mermaid. CI suggests links for a new skill from shared tags.

### 6. Later

Starter kits (sets of skills for a use case). A GitHub Pages site and the Agent Skills well-known discovery index stay
parked: the index installs only `SKILL.md` and its pinned digests go stale.

## Changes to the original design

The [original design](2026-07-01-skill-dictionary-design.md) chose a hand-edited README with no generation tooling.
Tags, search and the duplicate check need structured data, so the README tables become generated. Collections,
registries and plugin marketplaces stay hand-edited rows for now.

## Open questions

- Duplicate thresholds (0.9 and 0.6) are not yet measured on real submissions.
- Stale submission PR #32 (`slack-gif-creator`) and test issue #31: merge or close.
