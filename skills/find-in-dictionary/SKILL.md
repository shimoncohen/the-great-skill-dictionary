---
name: find-in-dictionary
description: Finds a vetted agent skill for a task in The Great Skill Dictionary, a curated catalog with maturity, token cost, tags and install commands, then falls back to the open skills.sh index. Use when the user asks for a skill, plugin or tool to do something ("is there a skill for X", "find me a skill that...", "what should I install to..."), or before writing a workflow from scratch that a published skill may already cover.
license: MIT
---

# Find in dictionary

The catalog lists each skill with its category, tags, maturity (`stable`, `beta`, `experimental`, `archived`), the
agents it was tested on (`CC` Claude Code, `CX` Codex, `GM` Gemini CLI, `CP` Copilot CLI, `✅ any`), its token cost
(on invoke / always on), an install command and a link to its skills.sh page (`skills_sh`), which shows how many
times it was installed and its security audits.

## 1. Read the catalog

Match by meaning, not by words: a user who wants to "make my deck look nicer" needs a slides skill even if neither
word appears in its description.

No clone is needed: every file below is on the web. In a clone, read the local copies instead.

```bash
base=https://raw.githubusercontent.com/shimoncohen/the-great-skill-dictionary/main
curl -fsSL "$base/llms.txt"                 # the starter kits and the tag list: read this first
curl -fsSL "$base/llms/kits/frontend.txt"   # one starter kit, with all its install commands
curl -fsSL "$base/llms/tags/slides.txt"     # one tag's skills
curl -fsSL "$base/index.json"               # every field of every skill
```

1. For a broad request, such as setting up for frontend work or backend work in Go, offer the closest starter kit
   from `llms.txt` first: its file, `llms/kits/<kit>.txt`, lists a curated set of skills that work together, their
   total cost and every install command. A language kit includes the Backend kit's skills. Then go on with the tags
   if the user wants something the kit lacks.
2. Pick the 3 to 5 tags closest in meaning to the task, such as `slides`, `presentations` and `ui-design` for the
   deck above.
3. Read each tag's file, `llms/tags/<tag>.txt`. Skills listed under several of your
   tags are the strongest matches.
4. A tag file with more than 100 skills lists the other tags its skills carry instead: follow the one closest to
   the task, `llms/tags/<tag>/<other>.txt`.
5. Nothing fits? Pick a few neighbouring tags and read those.

Recommend only skills named in these files, by the name they give: a skill already installed in your own
environment is not a catalog entry, even when it has a similar name. Each line gives the skill's name, what it
does, its category, tags, maturity and install command. For the other fields
(agents, token cost, license, relations, skills.sh page), look the skill up in `index.json`.

For an exact filter in a clone, `scripts/find.py` matches words, not meaning, so use it to narrow, not to decide:

```bash
python3 scripts/find.py --tag playwright                   # every skill with a tag
python3 scripts/find.py "<task>" --agent CC --limit 20     # skills tested on this agent, plus ✅ any
```

## 2. Pick and present

For a kit, show its title, what it is for, its skills and its always-on total, and offer to run its install commands.
Otherwise show the user the best two or three: name, one line on what it does, maturity, agents, cost and the install
command. Prefer `stable` over `beta`, skills tested on the user's agent, and a lower always-on cost when the rest is
equal. Before recommending one, open its skills.sh page and mention any audit marked as a warning or failure, with the
reason its report gives. Say why each fits the task. If two overlap, say which you would pick and why.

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
