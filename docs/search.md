# Searching the catalog

- [Command](#command)
- [How results are ranked](#how-results-are-ranked)
- [Files for agents](#files-for-agents)
- [skills.sh installs and audits](#skillssh-installs-and-audits)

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

It exits with 0 when it prints results and 1 when nothing matches. In that case it suggests `npx skills find`, which
searches the wider, unvetted skills.sh index.

## How results are ranked

1. **Text match.** The query is scored against each skill's name, tags, description and category with BM25, the
   ranking most search engines start from. Rare words count for more than common ones. The name and tags count
   twice, because they are short and chosen on purpose. Filler words such as "make", "my" and "the" are ignored, and
   simple endings are trimmed, so "testing" matches "tests".
2. **Ties** go to the higher maturity (`stable`, then `beta`, `experimental`, `archived`), then to the skill with more
   [skills.sh](https://skills.sh) installs, then to the more portable skill (`✅ any`, then the most agents), then to
   the lower always-on token cost.

A skill that shares no word with the query is left out. When a good skill is missed because it uses other words, the
fix is a tag that names what it does (`slides` on `pptx`), not a change to the ranking.

## Files for agents

`python3 scripts/dictionary.py generate` writes both files from `skills/`, along with the README tables, and CI fails
when any of them is out of date.

- **[index.json](../index.json):** `categories`, `tags` (each tag in use with how many skills carry it) and `skills`.
  Each skill has every field of its file under `skills/`, plus `install`: the `npx skills add` command, or `null`
  when the skill has no `SKILL.md`. `skills_sh` is described below.
- **[llms.txt](../llms.txt):** the catalog in the [llms.txt](https://llmstxt.org/) format, one line per skill grouped
  by category, linking to each skill's `SKILL.md`.

## skills.sh installs and audits

Once a month, `scripts/skills_sh.py` looks up each skill that has a `SKILL.md` on [skills.sh](https://skills.sh), the
skills CLI's public index, and stores what it finds in the skill's `skills_sh` field:

- `installs`: how many times the skills CLI has installed it.
- `checked`: the month of the lookup, `YYYY-MM`.

`index.json` adds `url`, the skill's skills.sh page. That page lists the security audits from skills.sh's partners
(Gen Agent Trust Hub, Socket, Snyk and others), each linking to its full report. The catalog links to the audits
instead of copying their verdicts: the verdicts change often, and a bare "fail" needs the report to make sense.

The field is `null` in `index.json`, and absent from the skill file, until skills.sh lists the skill under its
`owner/repo/name`. The sweep never clears it: a failed call or a skill skills.sh stops listing keeps the last count,
and `checked` shows the month it is from. When skills.sh answers "too many requests", the sweep waits a minute and
retries once. The sweep never fails CI.

It matches skills through `https://skills.sh/api/search`, which needs no login but is not in the
[skills.sh API docs](https://skills.sh/docs/api): the documented search needs a Vercel login a GitHub Actions job
cannot get. If skills.sh changes it, the counts stop updating until the script is fixed.

`find.py` prints the install count and the audits page under each result.
