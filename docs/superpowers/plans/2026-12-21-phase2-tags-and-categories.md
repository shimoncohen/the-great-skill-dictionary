# Phase 2: tags and more categories

Design: [skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 2.

**Goal:** every skill carries one or more tags from a fixed vocabulary, the catalog gains four categories, and the new and
empty categories get their first skills.

**First questions**
- **Already exists:** `difflib.get_close_matches` (standard library) finds the closest tags; the Agent Skills name
  rule already in `catalog.py` checks the tag format. GitHub issue labels were ruled out as the vocabulary.
- **Better way:** one sorted `tags.json` list, with no per-tag descriptions, is the smallest vocabulary that CI can
  check and a reviewer can read in a diff.
- **Missing:** the category list lives in three places (code, README, issue form); a test now keeps the issue form in
  step with the code, and `generate --check` plus the link check cover the README.

## Decisions

- Keep specific tags (`pdf`, `playwright`), even ones only one skill uses: they make tool and file-type searches work.
- New categories: ☁️ DevOps & Cloud, 📊 Data & Analytics, 🤖 Agents & Orchestration, 📱 Mobile.
- 14 seed skills for the new and the three empty categories, picked from researched candidates (sources checked on
  `main`, licenses from the GitHub API). Maturity `stable` for official vendor skills and large packs, `beta`
  otherwise; `✅ any` agents for plain markdown, and the agents upstream names for skills that need an MCP server or
  a CLI.

## Tasks

1. `catalog.py`: `tags` field (one or more distinct words, no cap), `tags.json` load/save, unknown tags fail with the closest ones
   named.
2. Submissions: a required Tags field in the issue form. A new tag is added to `tags.json`, unless it is close to an
   existing one (likely a typo). The submission PR commits `tags.json`; its regeneration triggers on it.
3. Tag the 25 existing skills; add the four categories to the code, README and issue form.
4. Add the 14 seeds through `dictionary.py add`, then shorten their descriptions to the catalog's one-line style.
5. CONTRIBUTING: tags rule, and the three places a new category goes.

## Known limits

- The frontmatter reader cuts a multi-line plain description at its first line, so `android-cli`'s always-on cost was
  set by hand and the monthly sweep would undercount it until the reader is fixed.
- The open submission PR for `slack-gif-creator` predates the Tags field; it has to be merged or closed before this
  lands, or its regeneration fails.
