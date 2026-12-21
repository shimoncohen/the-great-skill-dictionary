# Searching the catalog

- [Command](#command)
- [How results are ranked](#how-results-are-ranked)
- [Files for agents](#files-for-agents)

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

`python3 scripts/dictionary.py generate` writes both files from `skills/`, along with the README tables, and CI fails
when any of them is out of date.

- **[index.json](../index.json):** `categories`, `tags` (each tag in use with how many skills carry it) and `skills`.
  Each skill has every field of its file under `skills/`, `relations` (empty when the file declares none, see
  [duplicates.md](duplicates.md)), plus `install`: the `npx skills add` command, and
  `skills_sh`: the skill's [skills.sh](https://skills.sh) page, which shows its install count and its security audits
  from skills.sh's partners (Gen Agent Trust Hub, Socket, Snyk and others), each linking to its report. Both are
  `null` when the skill has no `SKILL.md`.
- **[llms.txt](../llms.txt):** the catalog in the [llms.txt](https://llmstxt.org/) format, one line per skill grouped
  by category, linking to each skill's `SKILL.md`.
