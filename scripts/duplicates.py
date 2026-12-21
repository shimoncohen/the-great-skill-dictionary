"""Fail when two catalog skills look like duplicates and neither file says how they relate.

Usage: python3 scripts/duplicates.py   (from the repository root)
Exit codes: 0 no problems, 1 problems printed.
How similarity is scored and how to declare a relation: docs/duplicates.md.
"""
import math
import sys
from collections import Counter

import catalog
import find

THRESHOLD = 0.5


def vectors(skills):
    counts = [Counter(find.document(s)) for s in skills]
    doc_freq = Counter(t for c in counts for t in c)
    vecs = []
    for c in counts:
        weights = {t: tf * math.log(len(skills) / doc_freq[t]) for t, tf in c.items()}
        norm = math.sqrt(sum(w * w for w in weights.values())) or 1.0
        vecs.append({t: w / norm for t, w in weights.items()})
    return vecs


def similar_pairs(skills, threshold=THRESHOLD):
    vecs = vectors(skills)
    pairs = []
    for i, a in enumerate(vecs):
        for j in range(i + 1, len(vecs)):
            score = sum(w * vecs[j].get(t, 0.0) for t, w in a.items())
            if score >= threshold:
                pairs.append((score, skills[i], skills[j]))
    return sorted(pairs, key=lambda p: -p[0])


def declared(a, b):
    return any(r["skill"] == b["name"] for r in a.get("relations", [])) or \
        any(r["skill"] == a["name"] for r in b.get("relations", []))


def source_problems(skills):
    by_source = {}
    for s in skills:
        if s["source"]:
            by_source.setdefault(s["source"], []).append(s["name"])
    return [f"{' and '.join(names)} have the same source {src}. The catalog lists each skill once: "
            "keep one file and delete the other."
            for src, names in sorted(by_source.items()) if len(names) > 1]


def relation_problems(skills):
    by_name = {s["name"]: s for s in skills}
    problems = []
    for s in skills:
        for r in s.get("relations", []):
            target = by_name.get(r["skill"])
            if target is None:
                problems.append(f"skills/{s['name']}.json relates to {r['skill']}, which is not in the catalog.")
            elif target is s:
                problems.append(f"skills/{s['name']}.json relates to itself.")
            elif r["kind"] == "replaces" and target["maturity"] != "archived":
                problems.append(f"skills/{s['name']}.json replaces {target['name']}: set the maturity in "
                                f"skills/{target['name']}.json to archived.")
    return problems


def similarity_problems(skills, threshold=THRESHOLD):
    return [
        f"{a['name']} and {b['name']} look alike (similarity {score:.2f}, the limit is {threshold}). "
        "If one copies the other, keep one file and delete the other. Otherwise add this entry to the "
        f"\"relations\" list of skills/{a['name']}.json or of skills/{b['name']}.json (naming the other skill), "
        "creating the list if it is missing:\n"
        f"  {{\"skill\": \"{b['name']}\", \"kind\": \"alternative_to\", "
        "\"reason\": \"<one sentence: how the two differ, so a user can pick one>\"}\n"
        "Use \"kind\": \"pairs_with\" when they are used together, or \"replaces\" when "
        f"{a['name']} supersedes {b['name']} (and set {b['name']}'s maturity to archived)."
        for score, a, b in similar_pairs(skills, threshold) if not declared(a, b)
    ]


def problems(skills, threshold=THRESHOLD):
    return source_problems(skills) + relation_problems(skills) + similarity_problems(skills, threshold)


def main():
    found = problems(catalog.load_skills())
    if found:
        print("\n\n".join(found))
        return 1
    print("No undeclared duplicates.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
