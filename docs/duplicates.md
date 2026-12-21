# Duplicate check

- [What fails](#what-fails)
- [Declaring a relation](#declaring-a-relation)
- [How similarity is scored](#how-similarity-is-scored)

## What fails

`python3 scripts/duplicates.py` runs in CI on every pull request and needs only Python 3. It fails when:

- **Two skills have the same `source`.** The catalog lists each `SKILL.md` once, so one of the files has to go. No
  relation can clear this.
- **Two skills look alike and neither file says how they relate.** A pair scoring 0.5 or more fails until one of the
  two files declares a relation to the other. The error names both skills and prints the exact entry to add.
- **A relation is wrong:** it names a skill that is not in the catalog or the skill itself, or it `replaces` a skill
  whose maturity is not `archived`.

When a submission issue produces a skill that looks like an existing one, the bot still opens the pull request and
comments the same message on the issue (only when it first opens the pull request, not when it regenerates one). CI
on that pull request stays red until a maintainer declares the relation or drops the skill.

## Declaring a relation

Add a `relations` list to one of the two skill files. Each entry names the other skill, a kind and one sentence
saying why both belong in the catalog:

```json
"relations": [
  {"skill": "writing-skills", "kind": "complements", "reason": "One sentence: what each does that the other does not."}
]
```

| Kind | Meaning |
| --- | --- |
| `complements` | Both stay: they overlap but each does something the other does not. |
| `replaces` | This skill supersedes the other one. Set the other skill's maturity to `archived` in the same PR. |

One side is enough; the check reads both files. [index.json](../index.json) lists each relation under the skill whose
file declares it.

## How similarity is scored

Each skill becomes the same list of words [find.py](search.md) builds for searching: its name and tags (counted
twice), description and category, without filler words and with simple endings trimmed. Words are weighted by TF-IDF
rather than find.py's BM25, so a word most skills share counts for little, and each pair is compared by
cosine similarity, from 0 (no words in common) to 1 (the same words).

The limit of 0.5 comes from the catalog and from real copies tried against it. A Slack GIF skill copied from another
repository scored 0.77 against `slack-gif-creator`, another `webapp-testing` 0.59 and another `pdf` 0.55. An unrelated
Helm skill scored 0.04. The weighting needs a catalog of more than a handful of skills: with only two, every word they
share weighs nothing. Among the skills already listed, the closest pairs were the three now declared as
`complements`, at 0.53 to 0.68; the next one down scored 0.48.
