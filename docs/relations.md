# Related skills

- [Kinds](#kinds)
- [Declaring a relation](#declaring-a-relation)
- [Where relations show](#where-relations-show)
- [Suggestions](#suggestions)

A relation says how two listed skills belong together: whether they are used together, whether a user should pick
one of them, or whether one replaces or needs the other. It helps a user choose, and it clears the
[duplicate check](duplicates.md) for two skills that look alike.

## Kinds

| Kind | Meaning | Shown on the declaring skill | Shown on the other skill |
| --- | --- | --- | --- |
| `pairs_with` | The two are used together, each doing its own part. | Goes well with | Goes well with |
| `alternative_to` | The two do the same job in different ways: pick one. | Alternatives | Alternatives |
| `replaces` | This skill supersedes the other. Set the other skill's maturity to `archived` in the same PR. | Replaces | Replaced by |
| `requires` | This skill needs the other to work, as its own `SKILL.md` says. | Requires | Required by |

## Declaring a relation

Add a `relations` list to one of the two skill files. Each entry needs three keys: `skill`, the other skill's name;
`kind`, one of the four above; and `reason`, one sentence that helps a user: how the two differ for `alternative_to`,
what each does for `pairs_with`.

```json
"relations": [
  {"skill": "ponytail-lite", "kind": "alternative_to", "reason": "Both are guardrails against over-engineering: karpathy-guidelines is a skill, ponytail-lite a single AGENTS.md file."}
]
```

One side is enough: the tag files and the graph show the relation from both skills. CI fails when a relation uses a
kind not in the table, names a skill that is not in the catalog or the skill itself, or `replaces` a skill that is not
`archived`.

## Where relations show

- **Tag files:** each skill's line in `llms/tags/<tag>.txt` lists its relations by label, such as
  "Goes well with: web-design-guidelines." This is where agents read them.
- **[graph.md](graph.md):** one Mermaid graph per category. A relation between two categories appears in both.
- **[index.json](../index.json):** each relation under the skill whose file declares it.

`python3 scripts/dictionary.py generate` rewrites all three from the skill files.

## Suggestions

`python3 scripts/related.py <name>`, run from the repository root once the skill's file is in `skills/`, lists
up to five skills that share tags with `<name>` and are not related to it yet. A tag few skills carry counts for more
than a common one. When a submission issue opens a pull request for a new skill, the bot comments these suggestions on
the pull request. They do not block it: the maintainer decides which, if any, become relations.
