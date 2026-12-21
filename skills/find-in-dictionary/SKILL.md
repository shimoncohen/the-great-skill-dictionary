---
name: find-in-dictionary
description: Finds a vetted agent skill for a task in The Great Skill Dictionary, a curated catalog with maturity, token cost, tags and install commands, then falls back to the open skills.sh index. Use when the user asks for a skill, plugin or tool to do something ("is there a skill for X", "find me a skill that...", "what should I install to..."), or before writing a workflow from scratch that a published skill may already cover.
license: MIT
---

# Find in dictionary

The catalog lists each skill with its category, tags, maturity (`stable`, `beta`, `experimental`, `archived`), the
agents it was tested on (`CC` Claude Code, `CX` Codex, `GM` Gemini CLI, `CP` Copilot CLI, `✅ any`), its token cost
(on invoke / always on), an install command and, when skills.sh lists it, its install count and a link to its
skills.sh page with the security audits (`skills_sh`).

## 1. Search the catalog

In a clone of the repo, rank skills for the use case:

```bash
python3 scripts/find.py "<the user's task in a few words>"
python3 scripts/find.py "<task>" --agent CC --limit 5     # skills tested on this agent, plus ✅ any
python3 scripts/find.py --tag playwright                   # every skill with a tag
python3 scripts/find.py "<task>" --json                    # all fields, for further filtering
```

Without a clone, fetch the index and match the task against each skill's `name`, `description` and `tags`:

```bash
curl -fsSL https://raw.githubusercontent.com/shimoncohen/the-great-skill-dictionary/main/index.json
```

`index.json` also lists every tag in use (`tags`, with counts) and every `category`, which helps pick words to search.

## 2. Pick and present

Show the user the best two or three: name, one line on what it does, maturity, agents, cost and the install command.
Prefer `stable` over `beta`, then more installs, skills tested on the user's agent, and a lower always-on cost when
the rest is equal. Before recommending one, open its skills.sh page and mention any audit marked as a warning or
failure, with the reason the report gives.
Say why each fits the task. If two overlap, say which you would pick and why.

## 3. Nothing fits? Search the wider ecosystem

```bash
npx skills find <keywords>
```

Results from there are not vetted by the catalog: check the repository, its license and the skills.sh audit before
recommending one, and say so to the user.

## 4. Install only after the user agrees

```bash
npx skills add <owner/repo> --skill <name>            # into this project
npx skills add <owner/repo> --skill <name> -g         # for every project
```

A skill whose install shows "see repo" has no `SKILL.md` for the skills CLI: follow the instructions in the repository
its `repo.url` links to.
