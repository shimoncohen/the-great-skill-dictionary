# Phase 6: starter kits

**Goal:** someone setting up for a kind of work (frontend, backend in their language, security review) installs a
fitting, graded set of skills in one step, and the set stays current without anyone remembering to update it. Design:
[skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 6.

**First questions**
- **Already exists:** `npx skills add owner/repo` installs one repository's skills, and a Claude Code plugin ships one
  author's skills; neither crosses publishers or carries the catalog's grading. Inside the repo, the category field,
  `generate` (`scripts/outputs.py` `write_outputs`), the tag-file line (`llms_line`), the `alternative_to` and
  `replaces` relations, the submission workflow's suggestion comment and the monthly re-measure workflow already do
  most of the work: kits reuse each instead of adding parallel machinery.
- **Better way:** membership lives on the skill, like its category, so a submission PR adds a skill to its kits and
  nothing else edits kit files. Totals are computed, never stored, so cost changes reach kits for free. Kits as saved
  searches were rejected: never stale, but not curated, and they would mix alternatives.
- **Missing:** kits go stale when nobody looks at them, so the monthly workflow keeps one review issue. Backend work
  depends on the language, so language kits extend a language-neutral Backend kit. The catalog has almost no backend
  skills, so this phase adds some, chosen by the maintainer from researched candidates.

## Tasks

1. `scripts/kits.py`: load `kits/*.json` and validate them against the skills (unknown kit, tag outside `tags.json`,
   empty kit, two `alternative_to` skills together, always-on over 1,000 tokens counting the parent, archived skill
   naming its replacement, bad `extends`). Skills gain an optional `kits` list. `generate --check` runs the checks.
2. Matching: `fitting_kits(skill, kits, skills)` returns the kits a skill fits (shares a kit tag, and a parent tag
   for an extending kit), minus those it would break (an alternative already inside, or over budget), each skip with
   its reason. `dictionary.py add` fills `kits` with it, and the submission PR comment lists the kits joined and
   skipped.
3. Outputs from `generate`: a "Starter kits" README section after "Installing skills"; a kit list in `llms.txt`;
   `llms/kits/<kit>.txt` with the parent's skills first and every install command; a top-level `kits` list in
   `index.json`. Stale kit files are removed like stale tag files.
4. Review: `python3 scripts/kits.py review --date YYYY-MM` prints kits reviewed 6 or more months ago and fitting
   skills added since each kit's review, or nothing. The monthly workflow gains `issues: write` and a step that
   creates, edits or closes the "Starter kits to review" issue from that output.
5. Data: a Backend category; backend skills the maintainer picks; the kits Frontend, Plan test debug, Security
   review, Office documents, Skill authoring, DevOps, Backend, and a language kit for each language with 3 chosen
   skills; `kits` on each skill, filled by task 2's matcher and checked by hand.
6. The `find-in-dictionary` skill offers a kit first for a broad request. Docs: a new `docs/kits.md`, the README,
   `docs/search.md`, CONTRIBUTING, and the add-paths of the submission and monthly workflows. Tests for each part.

## Checks

- Unit tests, `generate --check`, the duplicate check, the link check and actionlint pass.
- Matching is tested on fixtures for both skip reasons and for an extending kit.
- The review step runs once on GitHub through `workflow_dispatch` and opens the issue (or reports nothing due).
- A newcomer reading only the docs can find, install and propose a change to a kit (reader test).
