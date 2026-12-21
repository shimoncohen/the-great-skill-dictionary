# Phase 3c: agents pick skills by reading the catalog

**Goal:** an agent finds the right skill for a request worded differently from the skill's description, and keeps
doing so at thousands of skills. Design: [skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 3.

**First questions**
- **Already exists:** the [llms.txt](https://llmstxt.org/) convention already has the shape needed: `llms.txt` is a
  short entry point linking to detail files. The repo already generates `llms.txt` and keeps a tag vocabulary in
  `tags.json`, so the detail files are one per tag. Agent Skills load the same way (a short list first, details on
  demand).
- **Better way:** reading one full list costs about 85 tokens per skill and stops fitting at about 350 skills;
  category files fail the same way once one category is big. SQLite full-text search matches words like `find.py`'s
  BM25, so it misses the same skills. An embedding index would match meaning, but every query would need the same
  embedding model through an API key or a local model download, which agents can't do on their own and which breaks
  the repo's no-install rule. Tag routing keeps every file small: a few tokens per tag in the list, and a tag file
  splits by a second tag past 100 skills.
- **Missing:** tags must stay specific for this to work, so CONTRIBUTING gains a tagging rule, and the tags already
  close to umbrella tags are reviewed in issue #54. None of these files say which skills complement each other; that
  comes with the graph (phase 5).

## Tasks

1. `scripts/outputs.py` (new, so `catalog.py` stays under 400 lines) takes over `write_outputs` and renders
   `llms.txt` (read advice and every tag with its count) and `llms/tags/<tag>.txt` (one line per skill). A tag file
   over 100 skills lists its co-tags and links `llms/tags/<tag>/<other>.txt`, recursively; skills with no further tag
   stay in it. `generate` removes tag files and folders no skill uses, and `--check` flags them.
2. `.gitignore` lets the nested tag files in; the submission and re-measure workflows commit `llms/`.
3. The bundled `find-in-dictionary` skill picks 3 to 5 tags by meaning, reads their files and ranks skills found
   under several of them first; `find.py` stays for exact filters.
4. Docs: `docs/search.md`, README, CONTRIBUTING (tagging rule), the design spec.
5. Tests: the tag list, tag file contents, splitting and its recursion, stale file and folder removal.

## Checks

- Unit tests, `generate --check` and the duplicate check pass.
- 20 labelled everyday requests: `find.py`'s top three against an agent routing by tags, three agent runs, compared
  with the earlier runs that read the whole list.
