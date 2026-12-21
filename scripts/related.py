"""Suggest skills that may relate to one skill: those sharing its tags and not yet related to it.

Usage: python3 scripts/related.py NAME [--limit N]   (from the repository root)
Exit codes: 0 suggestions printed (or none found), 2 unknown skill.
Relation kinds and how to declare one: docs/relations.md.
"""
import argparse
import sys

import catalog
from relations import links


def suggestions(skills, name, limit=5):
    """[(other skill name, shared tags)], strongest first: a tag few skills carry counts for more."""
    carriers = {}
    for skill in skills:
        for tag in skill["tags"]:
            carriers[tag] = carriers.get(tag, 0) + 1
    me = next(s for s in skills if s["name"] == name)
    related = {other for names in links(skills).get(name, {}).values() for other in names}
    scored = []
    for other in skills:
        shared = [t for t in me["tags"] if t in other["tags"]]
        if other is me or other["name"] in related or not shared:
            continue
        scored.append((-sum(1 / carriers[t] for t in shared), other["name"], shared))
    return [(other, shared) for _, other, shared in sorted(scored)[:limit]]


def main(argv=None):
    parser = argparse.ArgumentParser(description="suggest skills that may relate to one skill")
    parser.add_argument("name")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args(argv)
    skills = catalog.load_skills()
    if args.name not in {s["name"] for s in skills}:
        print(f"no skill named {args.name}", file=sys.stderr)
        return 2
    found = suggestions(skills, args.name, args.limit)
    if not found:
        print(f"No skill shares a tag with {args.name}.")
        return 0
    print(f"Skills sharing tags with {args.name}. If one goes well with it, can replace it or is needed by it, add a "
          f"relation to skills/{args.name}.json (docs/relations.md):")
    for other, shared in found:
        print(f"- {other} (shares {', '.join(shared)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
