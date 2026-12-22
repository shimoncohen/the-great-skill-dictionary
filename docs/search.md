# Searching the catalog

- [Command](#command)
- [How results are ranked](#how-results-are-ranked)
- [Files for agents](#files-for-agents)
  - [How an agent should read them](#how-an-agent-should-read-them)

## Command

`scripts/find.py` reads [index.json](../index.json) and needs only Python 3, with no packages to install.

```bash
python3 scripts/find.py [QUERY] [--tag TAG]... [--category TEXT] [--agent CODE] [--limit N] [--json] [--index PATH]
```

| Option | Effect |
| --- | --- |
| `QUERY` | Words describing the use case. Leave it out to list every skill that passes the filters. |
| `--tag TAG` | Only skills with this tag. Repeat it to require several tags. [tags.json](../tags.json) lists them all. |
| `--category TEXT` | Only categories whose name contains the text, ignoring case: `--category devops`. |
| `--agent CODE` | Only skills tested on that agent (`CC`, `CX`, `GM`, `CP`), plus skills marked `✅ any`. |
| `--limit N` | At most N results; the default is 5. |
| `--json` | Print the matching skills with all their fields and a `score`. |
| `--index PATH` | Read another copy of `index.json`. |

Each result shows its install command and its skills.sh page. It exits with 0 when it prints results and 1 when
nothing matches. In that case it suggests `npx skills find`, which searches the wider, unvetted skills.sh index.

## How results are ranked

1. **Text match.** The query is scored against each skill's name, tags, description and category with BM25, the
   ranking most search engines start from. Rare words count for more than common ones. The name and tags count
   twice, because they are short and chosen on purpose. Filler words such as "make", "my" and "the" are ignored, and
   simple endings are trimmed, so "testing" matches "tests".
2. **Ties** go to the higher maturity (`stable`, then `beta`, `experimental`, `archived`), then to the more portable
   skill (`✅ any`, then the most agents), then to the lower always-on token cost.

A skill that shares no word with the query is left out. When a good skill is missed because it uses other words, the
fix is a tag that names what it does (`slides` on `pptx`), not a change to the ranking.

## Files for agents

`python3 scripts/dictionary.py generate` writes these files from `skills/` and `kits/`, along with the README tables,
and CI fails when any of them is out of date.

- **[index.json](../index.json):** `categories`, `tags` (each tag in use with how many skills carry it), `kits` and
  `skills`. Each kit has its file's fields, `extends` (`null` when it builds on no kit), its `skills` (the parent's
  first), its `always_on` and `invoke` totals and its `install` commands ([kits.md](kits.md)). Each skill has every
  field of its file under `skills/`, `relations` (empty when the file declares none, see
  [duplicates.md](duplicates.md)), `kits` (empty when it is in none), plus `install`: the `npx skills add` command, and
  `skills_sh`: the skill's [skills.sh](https://skills.sh) page, which shows its install count and its security audits
  from skills.sh's partners (Gen Agent Trust Hub, Socket, Snyk and others), each linking to its report. Both are
  `null` when the skill has no `SKILL.md`, and `skills_sh` is also `null` when skills.sh has no page for it
  (`"skills_sh_page": false` in its file).
- **[llms.txt](../llms.txt):** the entry point, in the [llms.txt](https://llmstxt.org/) format. It says how to
  read the catalog, lists the starter kits and lists every tag with how many skills carry it, a few tokens per tag.
- **`llms/kits/<kit>.txt`:** a starter kit's description, its totals, one line per skill (the parent kit's first) in
  the tag files' format, and every install command.
- **`llms/tags/<tag>.txt`:** every skill with that tag, one line each: name, what it does, category, tags, maturity,
  related skills ([relations.md](relations.md)), install command, and a link to its `SKILL.md`. For example [llms/tags/playwright.txt](../llms/tags/playwright.txt).
- **`llms/tags/<tag>/<other>.txt`:** once a tag has more than 100 skills, its file lists the other tags its skills
  carry with their counts, and each pair gets its own file of the skills carrying both. Skills with no other tag stay
  in the tag's file. Splitting repeats the same way if a pair's file passes 100.

`generate` deletes tag and kit files and folders once no skill or kit needs them. The tag itself stays in
[tags.json](../tags.json) for later skills; only tags in use appear in `llms.txt` and `index.json`.

### How an agent should read them

`find.py` matches words, so it misses a skill described in other words than the query. An agent can match by
meaning instead, as long as it reads the skills. No file it reads grows with the catalog, so this holds at thousands
of skills:

1. Read `llms.txt`. For a broad request, such as setting up for backend work in Go, offer the closest starter kit
   first. Otherwise, or for what the kit lacks, pick the 3 to 5 tags closest in meaning to the request.
2. Read those tags' files. Skills found under several of them are the strongest matches.
3. When a tag's file lists other tags instead of skills, follow the one closest to the request.

This depends on tags naming what a skill does, as specifically as a user would say it. A tag carried by most
skills would make its file an index with little to choose by; the tagging rule in
[CONTRIBUTING.md](../CONTRIBUTING.md#rules) keeps tags specific.

The bundled `find-in-dictionary` skill follows these steps and uses `find.py` only for exact filters.
