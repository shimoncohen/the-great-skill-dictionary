# Skill catalog: data files, tags, search, duplicate check, related skills and starter kits

- [TLDR](#tldr)
- [First questions](#first-questions)
- [Decisions](#decisions)
- [Phases](#phases)
  - [1. One JSON file per skill](#1-one-json-file-per-skill)
  - [2. Tags and more categories](#2-tags-and-more-categories)
  - [3. Search for agents and people](#3-search-for-agents-and-people)
  - [4. Duplicate check in CI](#4-duplicate-check-in-ci)
  - [5. Related skills and a graph](#5-related-skills-and-a-graph)
  - [6. Starter kits](#6-starter-kits)
  - [7. Later](#7-later)
- [Changes to the original design](#changes-to-the-original-design)
- [Open questions](#open-questions)

## TLDR

The README tables become generated output. Each skill lives in `skills/<name>.json` with its existing fields
(category, trigger, agents, cost, maturity, license, last edit, repo) plus, in later phases, tags and related skills.
That one change makes the rest cheap: a machine-readable index for agents, a tag vocabulary checked in CI, a blocking
duplicate check on PRs, a graph of related skills, and starter kits that keep themselves current.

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
| Duplicates | Blocking: CI fails on a shared `source`, and on any pair scoring 0.5 or more (TF-IDF cosine) unless one of the two files declares a relation (any kind, see related skills below) with a one-sentence reason. The spec's first 0.9 block and 0.6 warning would have caught none of three real copies (0.55 to 0.77). |
| Search surface | `index.json`, the llms files, a `find` command and a bundled skill. Agents pick skills by reading the catalog, not by `find`'s word matching: the tag list in `llms.txt`, then the files of the 3 to 5 tags that fit. A tag file over 100 skills splits by a second tag, so no file grows with the catalog. No hosted site, MCP server or embedding index for now. |
| Grading | The Maturity column stays as is. |
| Starter kits | `kits/<name>.json` holds a kit's title, description, tags and `reviewed` month; each skill lists its kits, filled in automatically from tag matches when a submission becomes a PR. CI keeps kits valid, and a monthly issue lists kits due for review. |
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

A third PR lets agents reason instead of match words, built for thousands of skills from the start. `llms.txt`
lists every tag with its count, and `llms/tags/<tag>.txt` lists that tag's skills. The bundled skill picks the 3 to 5
tags closest in meaning to the request and reads only their files; skills under several of them are the strongest
matches. A tag file over 100 skills becomes a list of the other tags its skills carry, each pair with its own file,
splitting again the same way if needed. This needs specific tags, so CONTRIBUTING gains a tagging rule (no umbrella
tags; broad grouping is the category's job). Reading one full list was rejected because it stops fitting at about 350
skills, and category files because one category of a big catalog is itself too big. SQLite full-text search was
rejected because it matches words just like BM25. An embedding index was rejected because every query would need the
same model, through an API key or a local model download.

### 4. Duplicate check in CI

`scripts/duplicates.py` compares every pair of skills on every PR (TF-IDF cosine over the words `find.py` searches)
and fails at 0.5 or more unless one file of the pair has a `relations` entry for the other, of any kind (phase 5),
with a reason. `replaces` requires the old skill to be `archived`. A shared `source` always fails. The
submission workflow comments the same message on the issue; the maintainer declares the relation at review.
[docs/duplicates.md](../../duplicates.md) has the measurements.

### 5. Related skills and a graph

The `relations` field from phase 4 takes four kinds: `pairs_with`, `alternative_to`, `replaces` and `requires`.
`complements` is retired, since it meant both "use together" and "pick one". The similarity check stays blocking;
its message suggests `alternative_to`, so users see how two similar skills differ and pick one. Each skill's line in
the tag files lists its relations from both sides, where agents read them, instead of a README column (the tables
already have 10). `docs/graph.md` draws one Mermaid graph per category, since one graph of the whole catalog would be
unreadable at scale. `scripts/related.py` suggests relations from shared tags, weighting rare tags higher, and the
submission workflow comments them on new PRs without blocking. Relations for the skills already listed were proposed
from that list and the skills' own `SKILL.md` text, and approved by the maintainer.

### 6. Starter kits

A kit is a set of skills for one use case, such as frontend or backend work, with its total cost. Existing bundles
cover one publisher each: `npx skills add owner/repo` installs one repository's skills, and a Claude Code plugin ships
one author's skills. A kit crosses publishers and is graded like the rest of the catalog.

**Data.** `kits/<name>.json` holds `name`, `title`, `description`, `tags` (from `tags.json`), `reviewed` (a month,
such as `2026-12`) and an optional `extends` (another kit's name). Membership lives on the skill, like its category: an
optional `kits` list in `skills/<name>.json`. A skill fits a kit when it shares one of the kit's tags; for a kit that
extends another, it must also share a tag with the parent, so `python` alone does not put a notebook skill in a Python
backend kit.

**Staying current.** Kits go stale in four ways, and each has an answer:

| How a kit goes stale | What keeps it current |
| --- | --- |
| Its skills' costs change | Totals are computed by `generate`, so the monthly re-measure updates them. |
| A skill in it is archived or replaced | CI fails and names the replacement when a `replaces` relation exists. |
| A fitting skill is added to the catalog | A submission PR gets `kits` filled in from the kits that share a tag with it, so it joins on merge. |
| Nobody has looked at it in a while | The monthly workflow keeps one issue, "Starter kits to review", listing kits reviewed 6 or more months ago and fitting skills added since. Bumping `reviewed` clears a kit. |

The automatic fill skips a kit when the skill is an `alternative_to` a skill already in it, or when it would push the
kit over the budget, and the PR comment says which and why. The maintainer can change `kits` before merging.

**Checks** (`generate --check`): a skill names an unknown kit; a kit uses a tag outside `tags.json`; a kit has no
skills; a kit holds two skills that are `alternative_to` each other; a kit's always-on total is over 1,000 tokens;
a kit holds a skill that `requires` one outside it; a kit holds an archived skill; a kit extends an unknown kit, itself, or a kit that extends another.

**Outputs.** A "Starter kits" README section after "Installing skills" (one row per kit: title, skills, always-on
and invoke totals). A kit list in `llms.txt` linking `llms/kits/<kit>.txt`, which holds the kit's description and each
skill's tag-file line with its install command. A top-level `kits` list in `index.json`. The `find-in-dictionary`
skill offers a kit first for a broad request. Code lives in a new `scripts/kits.py`, since `dictionary.py` is
already over 400 lines.

**Extending kits.** A language kit, such as Backend: Python, `extends` the language-neutral Backend kit. Its outputs
list the parent's skills first, its install commands cover both, and its totals and budget count both. A kit may
extend one kit that extends nothing, so chains stay one level deep. A language kit is added once it has 3 skills of
its own.

**First kits:** Frontend, Plan test debug, Security review, Office documents, Skill authoring, DevOps, Backend, and
Backend: Python, Java, Go, Node and Rust. There is no Research kit, because its two skills are alternatives. Backend
holds language-neutral skills (API design, auth, migrations, Postgres, Docker Compose, observability, messaging);
each language kit holds 3 skills for its frameworks and data access, such as FastAPI, Django and Python
observability. This phase adds those backend skills, chosen by the maintainer from researched candidate lists, and a
Backend category.

### 7. Later

A GitHub Pages site and the Agent Skills well-known discovery index stay
parked: the index installs only `SKILL.md` and its pinned digests go stale.

## Changes to the original design

The [original design](2026-07-01-skill-dictionary-design.md) chose a hand-edited README with no generation tooling.
Tags, search and the duplicate check need structured data, so the README tables become generated. Collections,
registries and plugin marketplaces stay hand-edited rows for now.

## Open questions

- The 0.5 limit is measured on the catalog and three hand-picked copies, not yet on real submissions.
- The 1,000-token kit budget and the 6-month review interval are first guesses, to tune once kits are used.
- Stale submission PR #32 (`slack-gif-creator`) and test issue #31: merge or close.
