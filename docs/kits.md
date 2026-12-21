# Starter kits

- [Installing a kit](#installing-a-kit)
- [Kit files](#kit-files)
- [Joining a kit](#joining-a-kit)
  - [Automatic joining](#automatic-joining)
- [Kits that build on another](#kits-that-build-on-another)
- [Checks](#checks)
- [Keeping kits current](#keeping-kits-current)
- [Proposing a kit](#proposing-a-kit)

A starter kit is a set of listed skills for one kind of work, such as frontend or backend work, picked so they work
together without overlap. Unlike `npx skills add owner/repo`, which installs one publisher's skills, a kit can mix
publishers, and every skill in it carries the catalog's grading.

## Installing a kit

The README's "Starter kits" section lists every kit with its skills and total token cost. Each kit links its file,
`llms/kits/<kit>.txt`, which describes every skill in one line and ends with all the install commands:

```bash
curl -fsSL https://raw.githubusercontent.com/shimoncohen/the-great-skill-dictionary/main/llms/kits/frontend.txt
```

Its "Install them all" block installs the whole kit; or run only the commands you want. Add `-g` to each to install
for every project. A skill with no `SKILL.md` has no command,
and the file says to follow its repository instead. `index.json` has the same data under `kits`.

The always-on total is what the kit adds to every conversation (each skill's name and description). A kit may add at
most 1,000 always-on tokens, its parent kit included.

## Kit files

`kits/<name>.json` describes a kit. It holds no skill list: skills name their kits (see the next section).

```json
{
  "name": "frontend",
  "title": "Frontend",
  "description": "Design, build, review and test web interfaces.",
  "tags": ["frontend", "ui-design", "react", "accessibility", "css"],
  "reviewed": "2026-12"
}
```

| Field | Meaning |
| --- | --- |
| `name` | The file name without `.json`: lowercase letters, digits and single hyphens. |
| `title` | The name shown in the README and the kit file. |
| `description` | One sentence on the work the kit is for. |
| `tags` | Tags from [tags.json](../tags.json). A skill added with `add` that carries one joins it (see below). |
| `reviewed` | The month someone last checked the kit's skills, `YYYY-MM`. |
| `extends` | Optional: the kit this one builds on (see [Kits that build on another](#kits-that-build-on-another)). |

## Joining a kit

A skill joins a kit through an optional `kits` list in its file, `skills/<name>.json`, like its category:

```json
"kits": ["frontend"]
```

Run `python3 scripts/dictionary.py generate` after changing it. The README section, `llms.txt`, the kit files and
`index.json` are regenerated from these lists, so their totals follow every change in the skills' costs.

### Automatic joining

A skill added with `python3 scripts/dictionary.py add`, which the issue form runs, gets its `kits` filled in. A skill
added by hand in a PR does not. It joins each kit that shares one of its tags,
unless:

- a skill already in the kit, or in the kit it builds on, is an `alternative_to` it ([relations.md](relations.md)),
  since a kit holds one of each pair;
- it `requires` a skill that is in neither the kit nor the kit it builds on;
- adding it would put the kit (its parent included), or a kit that builds on it, over the 1,000-token always-on budget;
- it also fits a kit that builds on this one (passes the tag test above for that kit), which it joins instead. If
  the child kit then keeps it out, it joins neither, and the comment says why.

For example, Backend has the tags `api, auth, sql, postgres, migrations, observability, queues` and Backend: Python
has `python, fastapi, django`. A skill tagged `python, api` fits both, so it joins Backend: Python and is left out of
Backend. Each kit's tags are in its `kits/<name>.json`.

The submission PR gets a comment listing the kits the skill joined and the ones it was kept out of, with the reason.
The maintainer changes `kits` before merging when the match is wrong. To see the same list for any skill:

```bash
python3 scripts/kits.py fit <skill-name>
```

## Kits that build on another

Backend work differs by language, so Backend holds the language-neutral skills (API design, auth, migrations,
databases, messaging, observability) and each language kit, such as Backend: Python, sets `"extends": "backend"`.
A language kit's file lists Backend's skills first, its install commands cover both, and its totals and budget count
both.

A skill joins a language kit automatically only when it shares a tag with the language kit and another with Backend,
so a Python notebook skill does not land in Backend: Python. A kit may build on one kit that builds on nothing.
A language kit is added once the catalog has 3 skills for it.

## Checks

`python3 scripts/dictionary.py generate --check`, which CI runs, fails when the generated files (README section,
`llms.txt`, `llms/kits/`, `index.json`) are out of date, and when:

- a skill names a kit with no file;
- a kit file has a wrong field, or a tag missing from `tags.json`;
- a kit has no skills of its own;
- a kit holds two skills that are `alternative_to` each other, counting its parent's skills;
- a kit holds a skill that `requires` one not in the kit or its parent;
- a kit's always-on total, its parent included, is over 1,000 tokens;
- a kit holds an archived skill (the message names the skill that `replaces` it, when there is one);
- a kit builds on a kit that does not exist, on itself, or on a kit that builds on another.

## Keeping kits current

Costs update on their own: the monthly re-measure changes the skills' costs, and the kit totals are computed from
them. A kit still needs a person when better skills arrive, so the same monthly workflow keeps one GitHub issue,
"Starter kits to review". It lists every kit reviewed 6 or more months ago and every skill added since a kit's review
that shares the kit's tags but is not in it. Each line is a checkbox. To clear a kit, change its skills if needed and
set its `reviewed` to the current month in a PR. A kit that is due does not fail CI; it only appears in the issue.
The workflow runs on the first of each month, and closes the issue when no kit is due.

The same list prints locally:

```bash
python3 scripts/kits.py review --date 2026-12
```

## Proposing a kit

Open a PR that adds `kits/<name>.json`, adds the kit's name to the `kits` list of each skill it holds, and runs
`generate`. The checks above must pass. Say in the PR what kind of
work the kit is for and why each skill is in it.
