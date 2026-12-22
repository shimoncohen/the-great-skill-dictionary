# Contributing

Preferred: open a [Skill submission issue](../../issues/new?template=skill-submission.yml). Automation reads the `SKILL.md`, fills in every field and opens a PR.

For a manual PR, add one file, `skills/<skill-name>.json`, then regenerate. `generate` rewrites the README skill tables and starter kits section, [index.json](index.json), [docs/graph.md](docs/graph.md), [llms.txt](llms.txt), the tag files under `llms/tags/` and the kit files under `llms/kits/`; don't edit them by hand: CI fails when they don't match `skills/`.

```sh
python3 scripts/dictionary.py generate          # rewrite README tables, index.json, graph and llms files from skills/
python3 scripts/dictionary.py generate --check  # what CI runs
```

## Skill file template

```json
{
  "name": "skill-name",
  "description": "One-line description of what it does",
  "category": "🧪 Testing",
  "tags": ["e2e-testing", "playwright"],
  "trigger": "auto",
  "agents": ["✅ any"],
  "maturity": "stable",
  "license": "MIT",
  "last_edit": "2026-12-01",
  "cost": {"invoke": 2000, "always_on": 100, "measured": "2026-12"},
  "repo": {"label": "owner/repo", "url": "https://github.com/owner/repo/tree/main/skills/skill-name"},
  "source": "https://raw.githubusercontent.com/owner/repo/main/skills/skill-name/SKILL.md"
}
```

## Rules

1. **One file per skill**, named after the skill, in the single best-fit category. The README sorts rows by name.
2. **Name:** the `name` from the skill's `SKILL.md` frontmatter: lowercase letters, digits and single hyphens, at most 64 characters (the [Agent Skills](https://agentskills.io/specification) rule).
3. **Category:** one of the README's category headings, emoji included.
   **Tags:** one or more words from [tags.json](tags.json), lowercase with hyphens. Prefer an existing tag; CI names the closest ones when a tag is unknown. To add a new tag, add it to `tags.json` (kept sorted) in the same PR. Issue submissions add new tags for you, unless the tag looks like a typo of an existing one.
   Tag what the skill does and what it works with, as specifically as a user would say it: a Python linting skill gets `python` and `linting`, not `programming`. Add as many tags as are true of the skill, but no umbrella tags that would fit most skills; broad grouping is the category's job. Agents find skills by reading the files of the few tags that fit a request ([docs/search.md](docs/search.md#how-an-agent-should-read-them)), so a broad tag hides its skills among many others.
   A tag stays in `tags.json` after its last skill is removed, so it is there to reuse. Until a skill carries it again, it is left out of `llms.txt`, `index.json` and the tag files.
4. **Trigger:** `manual` (user runs a slash command) / `auto` (model activates it when relevant) / `always-on` (hook or system-level, active every turn).
5. **Agents:** `["✅ any"]` if the skill is plain portable markdown; otherwise the tested or restricted agents as legend codes (e.g. `["CC", "CX"]`).
6. **Cost:** approximate token counts as integers; the README rounds them.
   - `always_on` ≈ tokens of the skill's frontmatter name + description (what sits in context every turn).
   - `invoke` ≈ tokens of the full `SKILL.md`.
   - Rough measure: `words × 1.3`. Example: `wc -w SKILL.md` → 1500 words ≈ `1950`.
   - `measured` is the month you measured, `YYYY-MM`. A category's "measured as of" footnote shows its newest month.
7. **Maturity:** `stable` / `beta` / `experimental` / `archived` — your honest judgment from repo activity and docs.
8. **License:** SPDX short form (`MIT`, `Apache-2.0`, …). Use `—` if unknown. If the code is public but not freely licensed, use `Source-available†` and add a note under the category's table explaining it.
9. **Last edit:** `YYYY-MM-DD` of the newest upstream commit touching the skill's directory. Use `—` if unknown — the monthly sweep fills and refreshes it for skills whose `repo.url` is a GitHub tree link. Submit skill URLs from the default branch or a tag; branch names containing `/` can't be resolved and show `—`.
10. **Repo:** `url` must start with `https://github.com/`; link the skill's directory (a tree link) when it has one. `label` is the link text.
11. **Source:** the raw `SKILL.md` URL the monthly sweep re-measures costs from, or `null` when there is none.
12. **Relations (optional):** CI fails when a skill looks like one already listed, or shares its `source`. If both belong in the catalog, add a `relations` list to either file naming the other skill, usually as `alternative_to`, with a one-sentence reason. Relations also record skills that go well together (`pairs_with`), replace (`replaces`) or need (`requires`) another; [docs/relations.md](docs/relations.md) shows the format, and `python3 scripts/related.py <name>` suggests candidates.
13. **Kits (optional):** a `kits` list names the [starter kits](docs/kits.md) the skill belongs to, such as `["frontend"]`. Issue submissions fill it from the kits that share the skill's tags; check it before merging. `python3 scripts/kits.py fit <name>` shows which kits a skill fits and why it was kept out of others.
14. **No skills.sh page (optional):** each skill links to its [skills.sh](https://skills.sh) page for installs and security audits. skills.sh shows a normal-looking page even for a skill it has never indexed, so the weekly link check (`.github/workflows/link-check.yml`, also run on PRs that change `index.json`) runs `python3 scripts/skills_sh.py`. It never fails CI; it prints a warning in the run, naming the skill and the fix. For a link that opens a missing page, add `"skills_sh_page": false` to the skill's file under `skills/` by hand and run `generate`, which hides the link. When skills.sh later adds the page, the check warns again: remove that line and run `generate`.

## Collections, registries & plugin rows

Preferred: open a [Collection / registry submission issue](../../issues/new?template=collection-submission.yml) with the GitHub repo URL and target table — automation infers the rest (license, stars badge) and opens a PR, same flow as skills. Automation handles GitHub-hosted entries only; non-GitHub registries (standalone sites) need a manual PR.

Claude Code **plugin marketplaces** (repos with a `.claude-plugin/marketplace.json`) have their own [Plugin marketplace submission issue](../../issues/new?template=plugin-submission.yml) — give the repo URL and a one-line description; automation infers license and badges and opens a PR into the [Plugin marketplaces](README.md#plugin-marketplaces) table. Submit an individual skill from within a plugin as a Skill instead.

PRs for repositories with **1000+ GitHub stars** merge automatically (star count checked server-side), provided the description is plain prose — no links, images, or HTML. Everything else waits for maintainer review. Skill submissions always get maintainer review regardless of stars.

For manual PRs: both tables include a **Stars** column and a **Last edit** column, each with a dynamic shields.io badge:

```markdown
![Stars](https://img.shields.io/github/stars/owner/repo?style=flat-square&label=%E2%AD%90)
![Last commit](https://img.shields.io/github/last-commit/owner/repo?style=flat-square&label=)
```

- Replace `owner/repo` with the entry's GitHub repository. Both badges update automatically — never hard-code star counts or dates.
- For entries not hosted on GitHub (e.g. standalone marketplaces), use `—` in the Stars cell and the Last edit cell.

## Preferred: submit via issue form

Open a [Skill submission issue](../../issues/new?template=skill-submission.yml) with just:
SKILL.md URL, category, tags, agents tested, and maturity. Automation fetches the skill,
infers name, description, license, and token counts, and opens a PR that a
maintainer reviews. No hand-edited tables, no transcription mistakes.

Manual PRs following the rules above remain welcome.

## Adding a category

A new category needs the same name, emoji included, in three places: `CATEGORIES` in `scripts/catalog.py`, a heading with an intro line and the "No skills cataloged yet" placeholder in README.md plus its entry in the README's Categories list, and the Category options in `.github/ISSUE_TEMPLATE/skill-submission.yml`. The tests, `generate --check` and the link check fail when one is missing.
