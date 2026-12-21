"""Find catalog skills for a use case, best match first.

Usage: python3 scripts/find.py [QUERY] [--tag TAG]... [--category TEXT] [--agent CODE] [--limit N] [--json]
                               [--index PATH]
Exit codes: 0 skills printed, 1 nothing matched, 2 bad arguments.
Ranking and filters: docs/search.md.
"""
import argparse
import json
import math
import os
import re
import sys
from collections import Counter

DEFAULT_INDEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "index.json")
MATURITY_RANK = {"stable": 0, "beta": 1, "experimental": 2, "archived": 3}
K1, B = 1.5, 0.75
STOPWORDS = {"a", "an", "and", "the", "or", "for", "to", "of", "in", "on", "with", "my", "me", "i", "it",
             "want", "need", "make", "use", "using", "how", "do", "can", "help", "some", "this", "that"}


def stem(word):
    # shortcut: suffix stripping, not a real stemmer; switch to one if queries miss obvious matches.
    for suffix in ("ing", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def tokens(text):
    return [stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]


def document(skill):
    # Name and tags count twice: they are short and chosen on purpose, the description is prose.
    key_words = " ".join([skill["name"], *skill["tags"]])
    return tokens(f"{key_words} {key_words} {skill['description']} {skill['category']}")


def bm25(docs, query):
    avg_len = sum(map(len, docs)) / len(docs)
    df = Counter(t for d in docs for t in set(d))
    scores = []
    for doc in docs:
        tf = Counter(doc)
        score = 0.0
        for term in set(query):
            if term in tf:
                idf = math.log(1 + (len(docs) - df[term] + 0.5) / (df[term] + 0.5))
                score += idf * tf[term] * (K1 + 1) / (tf[term] + K1 * (1 - B + B * len(doc) / avg_len))
        scores.append(score)
    return scores


def portability(skill):
    return 5 if "✅ any" in skill["agents"] else len(skill["agents"])


def matches_filters(skill, tags, category, agent):
    return (set(tags) <= set(skill["tags"])
            and (not category or category.lower() in skill["category"].lower())
            and (not agent or agent in skill["agents"] or "✅ any" in skill["agents"]))


def installs(skill):
    return (skill.get("skills_sh") or {}).get("installs", 0)


def skills_sh_line(skill):
    stats = skill.get("skills_sh")
    if not stats:
        return None
    audit = ", ".join(f"{k} {v}" for k, v in sorted(stats["audits"].items())) or "not audited yet"
    return f"   skills.sh: {stats['installs']:,} installs | audits: {audit} ({stats['checked']})"


def rank(skills, query="", tags=(), category=None, agent=None):
    """Matching skills as (score, skill), best first. Scores come from the whole
    catalog, so a filter does not change how rare a word counts as."""
    query_terms = tokens(query)
    scores = bm25([document(s) for s in skills], query_terms) if skills else []
    hits = [(score, s) for score, s in zip(scores, skills)
            if (score > 0 or not query_terms) and matches_filters(s, tags, category, agent)]
    hits.sort(key=lambda h: (-round(h[0], 6), MATURITY_RANK[h[1]["maturity"]], -installs(h[1]),
                             -portability(h[1]), h[1]["cost"]["always_on"], h[1]["name"]))
    return hits


def format_hit(position, skill):
    cost = skill["cost"]
    lines = [
        f"{position}. {skill['name']} ({skill['maturity']}, {skill['category']})",
        f"   {skill['description']}",
        f"   tags: {', '.join(skill['tags'])} | agents: {', '.join(skill['agents'])} "
        f"| cost ~{cost['invoke']} / ~{cost['always_on']} tokens (invoke / always-on)",
        skills_sh_line(skill),
        f"   install: {skill['install'] or 'see ' + skill['repo']['url']}",
    ]
    return "\n".join(line for line in lines if line)


def positive_int(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def parse_args(argv):
    parser = argparse.ArgumentParser(prog="find.py", description="Find catalog skills for a use case.")
    parser.add_argument("query", nargs="*", help="words describing the use case")
    parser.add_argument("--tag", action="append", default=[], help="only skills with this tag (repeatable)")
    parser.add_argument("--category", help="only categories containing this text, e.g. testing")
    parser.add_argument("--agent", choices=["CC", "CX", "GM", "CP"], help="only skills that run on this agent")
    parser.add_argument("--limit", type=positive_int, default=5, help="most results to show (default 5)")
    parser.add_argument("--json", action="store_true", help="print the matching skills as JSON")
    parser.add_argument("--index", default=DEFAULT_INDEX, help="path to index.json")
    return parser.parse_args(argv)


def main(argv):
    args = parse_args(argv)
    with open(args.index) as f:
        skills = json.load(f)["skills"]
    query = " ".join(args.query)
    hits = rank(skills, query, args.tag, args.category, args.agent)[: args.limit]
    if not hits:
        print(f"No catalog skill matched. Search the wider ecosystem: npx skills find {query}".rstrip(),
              file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps([dict(s, score=round(score, 3)) for score, s in hits], indent=2, ensure_ascii=False))
    else:
        print("\n\n".join(format_hit(i, s) for i, (_, s) in enumerate(hits, 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
