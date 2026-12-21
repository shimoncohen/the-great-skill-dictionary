"""Starter kits: kits/<name>.json names a use case; skills join one through their `kits` list.

Usage (from the repository root):
  python3 scripts/kits.py fit NAME              kits NAME fits and the ones it was kept out of, with why
  python3 scripts/kits.py review --date YYYY-MM  kits due for review and fitting skills added since; empty if none
Exit codes: 0 done, 2 unknown skill. How kits work: docs/kits.md.
"""
import argparse
import json
import os
import subprocess
import sys

import catalog

KITS_DIR = "kits"
# Always-on tokens a kit, its parent included, may add to every conversation.
BUDGET = 1000
REVIEW_MONTHS = 6
KIT_FIELDS = ("name", "title", "description", "tags", "reviewed")


def validate_kit(kit, vocabulary):
    name = kit.get("name") if isinstance(kit, dict) else None
    if not isinstance(name, str) or not catalog._NAME_RE.match(name):
        raise ValueError(f"kit name must be a lowercase-hyphen word: {name!r}")
    if not set(KIT_FIELDS) <= set(kit) <= set(KIT_FIELDS) | {"extends"}:
        raise ValueError(f"kit needs exactly {', '.join(KIT_FIELDS)} and an optional extends: {name}")
    if not all(isinstance(kit[f], str) and kit[f].strip() for f in ("title", "description")):
        raise ValueError(f"kit title and description must be non-empty text: {name}")
    tags = kit["tags"]
    if not (isinstance(tags, list) and tags and len(set(tags)) == len(tags) and all(t in vocabulary for t in tags)):
        raise ValueError(f"kit tags must be distinct tags from {catalog.TAGS_FILE}: {name}")
    if not (isinstance(kit["reviewed"], str) and catalog._MONTH_RE.match(kit["reviewed"])):
        raise ValueError(f"kit reviewed must be a month, YYYY-MM: {name}")
    if "extends" in kit and not isinstance(kit["extends"], str):
        raise ValueError(f"kit extends must be a kit name: {name}")


def load_kits(kits_dir=KITS_DIR, tags_file=catalog.TAGS_FILE):
    if not os.path.isdir(kits_dir):
        return []
    vocabulary = catalog.load_tags(tags_file)
    kits = []
    for fn in sorted(os.listdir(kits_dir)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(kits_dir, fn)) as f:
            kit = json.load(f)
        validate_kit(kit, vocabulary)
        if fn != f"{kit['name']}.json":
            raise ValueError(f"file name must match the kit name: {fn} holds {kit['name']}")
        kits.append(kit)
    return sorted(kits, key=lambda k: (k.get("extends", k["name"]), "extends" in k, k["name"]))  # parents first


def own_members(kit, skills):
    return sorted((s for s in skills if kit["name"] in s.get("kits", [])), key=lambda s: s["name"])


def members(kit, kits, skills):
    """The parent's skills first, then the kit's own."""
    parent = next((k for k in kits if k["name"] == kit.get("extends")), None)
    inherited = own_members(parent, skills) if parent else []
    return inherited + [s for s in own_members(kit, skills) if s not in inherited]


def totals(kit, kits, skills):
    found = members(kit, kits, skills)
    return sum(s["cost"]["always_on"] for s in found), sum(s["cost"]["invoke"] for s in found)


def summary(kit, kits, skills):
    found = members(kit, kits, skills)
    always_on, invoke = totals(kit, kits, skills)
    return {"name": kit["name"], "title": kit["title"], "description": kit["description"], "tags": kit["tags"],
            "extends": kit.get("extends"), "reviewed": kit["reviewed"], "skills": [s["name"] for s in found],
            "always_on": always_on, "invoke": invoke,
            "install": [c for c in map(catalog.install_command, found) if c]}


def alternatives(skills):
    pairs = set()
    for s in skills:
        for r in s.get("relations", []):
            if r["kind"] == "alternative_to":
                pairs.add(frozenset((s["name"], r["skill"])))
    return pairs


def replacement(name, skills):
    return next((s["name"] for s in skills
                 if any(r["kind"] == "replaces" and r["skill"] == name for r in s.get("relations", []))), None)


def extends_problems(kit, by_name):
    parent = kit.get("extends")
    if parent is None:
        return []
    if parent == kit["name"]:
        return [f"kit {kit['name']} extends itself"]
    if parent not in by_name:
        return [f"kit {kit['name']} extends unknown kit {parent}"]
    if "extends" in by_name[parent]:
        return [f"kit {kit['name']} extends {parent}, which extends another kit; chains are one level deep"]
    return []


def kit_problems(kit, kits, skills, pairs):
    name, found = kit["name"], members(kit, kits, skills)
    if not own_members(kit, skills):
        return [f"kit {name} has no skills"]
    problems = []
    names = [s["name"] for s in found]
    problems += [f"kit {name} holds {a} and {b}, which are alternatives" for a, b in
                 (sorted(p) for p in pairs if p <= set(names))]
    always_on, _ = totals(kit, kits, skills)
    if always_on > BUDGET:
        problems.append(f"kit {name} adds {always_on} always-on tokens, over the {BUDGET} budget")
    for s in found:
        problems += [f"kit {name} holds {s['name']}, which requires {r['skill']}, not in the kit"
                     for r in s.get("relations", []) if r["kind"] == "requires" and r["skill"] not in names]
        if s["maturity"] == "archived":
            instead = replacement(s["name"], skills)
            problems.append(f"kit {name} holds archived skill {s['name']}"
                            + (f"; {instead} replaces it" if instead else ""))
    return problems


def check_kits(kits, skills):
    by_name = {k["name"]: k for k in kits}
    problems = [f"skill {s['name']} names unknown kit {k}" for s in skills for k in s.get("kits", [])
                if k not in by_name]
    pairs = alternatives(skills)
    for kit in kits:
        problems += extends_problems(kit, by_name) or kit_problems(kit, kits, skills, pairs)
    return problems


def tag_fit(skill, kit, by_name):
    if not set(skill["tags"]) & set(kit["tags"]):
        return False
    parent = by_name.get(kit.get("extends"))
    return parent is None or bool(set(skill["tags"]) & set(parent["tags"]))


def fitting_kits(skill, kits, skills):
    """(kits the skill joins, [(kit, why it was kept out)]). `skills` may hold the skill itself; it is left out."""
    others = [s for s in skills if s["name"] != skill["name"]]
    by_name = {k["name"]: k for k in kits}
    pairs = alternatives(others + [skill])
    fits = [k for k in kits if tag_fit(skill, k, by_name)]
    joined, skipped = [], []
    for kit in fits:
        child = next((k for k in fits if k.get("extends") == kit["name"]), None)
        if child:
            skipped.append((kit["name"], f"it fits {child['name']}, which extends this kit"))
            continue
        clash = next((s["name"] for s in members(kit, kits, others)
                      if frozenset((skill["name"], s["name"])) in pairs), None)
        if clash:
            skipped.append((kit["name"], f"{clash}, an alternative to it, is already in the kit"))
            continue
        inside = {s["name"] for s in members(kit, kits, others)}
        missing = [r["skill"] for r in skill.get("relations", [])
                   if r["kind"] == "requires" and r["skill"] not in inside]
        if missing:
            skipped.append((kit["name"], f"it requires {missing[0]}, which is not in the kit"))
            continue
        affected = [kit] + [k for k in kits if k.get("extends") == kit["name"]]
        over = [k for k in affected if totals(k, kits, others)[0] + skill["cost"]["always_on"] > BUDGET]
        if over:
            skipped.append((kit["name"], f"it would put {over[0]['name']} over the {BUDGET}-token always-on budget"))
            continue
        joined.append(kit["name"])
    return joined, skipped


def fit_text(name, joined, skipped):
    if not joined and not skipped:
        return f"{name} shares no tag with any starter kit.\n"
    lines = [f"Starter kits for {name} (docs/kits.md). Change `kits` in skills/{name}.json before merging if "
             "these are wrong:", ""]
    lines += [f"- Joins {k}." for k in joined]
    lines += [f"- Left out of {k}: {why}." for k, why in skipped]
    return "\n".join(lines) + "\n"


def months_between(earlier, later):
    (y1, m1), (y2, m2) = (map(int, earlier.split("-")), map(int, later.split("-")))
    return (y2 - y1) * 12 + m2 - m1


def added_months(skills_dir=catalog.SKILLS_DIR):
    """{skill name: YYYY-MM its file was first committed}, from git history."""
    out = subprocess.run(["git", "log", "--diff-filter=A", "--name-only", "--date=format:%Y-%m", "--format=%cd",
                          "--", skills_dir], capture_output=True, text=True, check=True).stdout
    added, month = {}, None
    for line in out.splitlines():
        if catalog._MONTH_RE.match(line):
            month = line
        elif line.endswith(".json"):
            added[os.path.basename(line)[:-5]] = month  # log runs newest first, so the last one wins
    return added


def review_text(kits, skills, added, date):
    by_name = {k["name"]: k for k in kits}
    lines = []
    for kit in kits:
        notes = []
        if months_between(kit["reviewed"], date) >= REVIEW_MONTHS:
            notes.append(f"last reviewed {kit['reviewed']}")
        new = [s["name"] for s in skills if kit["name"] not in s.get("kits", []) and tag_fit(s, kit, by_name)
               and added.get(s["name"], "0000-00") > kit["reviewed"]]
        if new:
            notes.append(f"skills added since that share its tags: {', '.join(new)}")
        if notes:
            lines.append(f"- [ ] **{kit['title']}** (`kits/{kit['name']}.json`): {'; '.join(notes)}.")
    if not lines:
        return ""
    return ("These starter kits need a look. Add or remove skills through their `kits` lists, then set the kit's "
            "`reviewed` to this month (docs/kits.md).\n\n" + "\n".join(lines) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description="starter kit matching and review")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("fit").add_argument("name")
    sub.add_parser("review").add_argument("--date", required=True, help="this month, YYYY-MM")
    args = parser.parse_args(argv)
    skills, kits = catalog.load_skills(), load_kits()
    if args.command == "review":
        print(review_text(kits, skills, added_months(), args.date), end="")
        return 0
    skill = next((s for s in skills if s["name"] == args.name), None)
    if skill is None:
        print(f"no skill named {args.name}", file=sys.stderr)
        return 2
    print(fit_text(args.name, *fitting_kits(skill, kits, skills)), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
