# Phase 1: one JSON file per skill

Design: [skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 1.

**Goal:** move the skill rows out of the README into `skills/<name>.json` and generate the tables from them, with the
README unchanged on the day of the switch.

**First questions**
- **Already exists:** the repo's own `build_row`, `cost_cell` and `split_section` render a row and find a category, so
  rendering reuses them (moved to `scripts/catalog.py`). No templating library needed for one table shape.
- **Better way:** generating whole tables replaces the text surgery (`insert_row`, `replace_cost_cell`,
  `replace_last_edit_cell`, `remeasure_text`) with one render step.
- **Missing:** a CI check that the README matches `skills/`, and a name check, since the frontmatter name becomes a
  file name.

## Tasks

1. `scripts/catalog.py`: skill file schema, validation (Agent Skills name rule), load, save in a fixed field order,
   and `render_readme`, which replaces each category's table or placeholder. The footnote shows the newest
   `cost.measured` month in the category.
2. Convert the 25 README rows to `skills/*.json`, taking `source` from `.github/skill-sources.json`
   (`ponytail-lite` has none). Check: `generate --check` passes on the unchanged README.
3. `scripts/dictionary.py`: `add` writes a skill file, `remeasure` updates the files, new `generate [--check]`. Remove
   the README text-editing helpers and `.github/skill-sources.json`.
4. Tests: rendering (round trip, sort, footnote, placeholder, backslashes, missing table), skill files (round trip,
   field order, file name, unsafe names, invalid fields), remeasure and last-edit refresh on skill dicts, and the
   `add` and `generate` commands.
5. Workflows: CI runs `generate --check`; the submission and monthly PRs commit `skills/`; regenerating submission PRs
   triggers on `skills/**`.
6. Docs: CONTRIBUTING describes the skill file and `generate`; README points to it.

## Behavior changes

- Adding a skill to a category sets that category's footnote to the current month (the footnote is the newest
  measured month). Before, adding a row left the footnote as it was.
- Skill names that break the Agent Skills rule are rejected. All 25 current names pass.
