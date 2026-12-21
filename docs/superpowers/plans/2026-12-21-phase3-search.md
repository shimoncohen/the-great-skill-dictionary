# Phase 3a: search for agents and people

**Goal:** an agent or a person finds the right skill for a use case from one file or one command, and installs it
with one command. Design: [skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 3.

**First questions**
- **Already exists:** Vercel's `skills` CLI installs a skill by name (`npx skills add owner/repo --skill name`) and
  searches the skills.sh index (`npx skills find`); the catalog links to both instead of copying them. No stdlib
  search library fits a 40-skill catalog better than a short BM25 function.
- **Better way:** search reads `index.json`, so `find.py` needs no catalog code and an agent without a clone can read
  the same file over HTTPS.
- **Missing:** two catalog entries did not install with the CLI: `react-best-practices` (upstream renamed it
  `vercel-react-best-practices`) and `ponytail-lite` (no `SKILL.md`). The first is renamed; the second shows
  "see repo". skills.sh installs and audits come in the next PR.

## Tasks

1. `catalog.py`: `install_command`, an Install column, `render_index`, `render_llms`, and `write_outputs`, which
   writes all three generated files (moved from `dictionary.py`).
2. `scripts/find.py`: BM25 over name, tags, description and category; ties by maturity, portability and always-on
   cost; `--tag`, `--category`, `--agent`, `--limit`, `--json`.
3. `skills/find-in-dictionary/SKILL.md`: search the catalog, fall back to `npx skills find`, install after the user
   agrees.
4. Docs: README "Finding skills", `docs/search.md`, CONTRIBUTING. Workflows commit `index.json` and `llms.txt`.
5. Tests for the index, `llms.txt`, ranking, filters and exit codes.

## Checks

- Unit tests, `generate --check` and the README link check pass.
- `npx skills add <repo> --list` lists every catalog skill that has a `SKILL.md`, and this repo's bundled skill.
