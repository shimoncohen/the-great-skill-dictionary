"""Skill catalog: one JSON file per skill under skills/, rendered into the README tables
and index.json; scripts/outputs.py writes them with the llms files."""
import difflib
import json
import os
import re

SKILLS_DIR = "skills"
TAGS_FILE = "tags.json"
README = "README.md"
INDEX_FILE = "index.json"
PLACEHOLDER = "No skills cataloged yet — [contribute](#contributing)!"
TABLE_HEADER = (
    "| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) "
    "| Maturity | License | Last edit | Repo | Install |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"
)
FOOTNOTE = "*Token counts approximate, measured as of {}.*"

CATEGORIES = {
    "🪙 Token Reduction", "🛠️ Engineering Workflow", "🧪 Testing",
    "🎨 Design & Frontend", "🌐 Web Development", "🖥️ Backend", "📚 Documentation",
    "🔒 Security", "🔌 API & Integration", "🧠 Memory & Knowledge",
    "⚙️ Automation & Scheduling", "🧩 Meta", "🔍 Research",
    "📄 Documents", "💼 Business & Productivity", "☁️ DevOps & Cloud",
    "📊 Data & Analytics", "🤖 Agents & Orchestration", "📱 Mobile",
}
AGENT_CODES = {"✅ any", "CC", "CX", "GM", "CP"}
MATURITIES = {"stable", "beta", "experimental", "archived"}
TRIGGERS = {"auto", "manual", "always-on"}
RELATION_KINDS = {"pairs_with", "alternative_to", "replaces", "requires"}

# Field order of a skill file, so every file diffs the same way.
FIELDS = ("name", "description", "category", "tags", "trigger", "agents", "maturity",
          "license", "last_edit", "cost", "repo", "source")
OPTIONAL_FIELDS = ("relations", "kits", "skills_sh_page")

# SECURITY: the name comes from an untrusted SKILL.md and becomes a file name.
# This is the Agent Skills spec's own rule (lowercase, digits, single hyphens),
# reused for tags.
_NAME_RE = re.compile(r"\A[a-z0-9]+(-[a-z0-9]+)*\Z")
_MONTH_RE = re.compile(r"\A\d{4}-\d{2}\Z")
_REPO_URL_RE = re.compile(r"\Ahttps://github\.com/[^/\s]+/[^/\s]+")
# Only table rows, one blank line and the footnote: a hand-written note inside
# the block makes the match fail loudly instead of being overwritten.
_TABLE_BLOCK_RE = re.compile(
    r"^\| Skill \|.*\n(?:\|.*\n)*\n\*Token counts approximate, measured as of \d{4}-\d{2}\.\*$"
    r"|^" + re.escape(PLACEHOLDER) + r"$",
    re.M,
)


def clean_cell(s):
    """Make untrusted text safe inside a markdown table cell."""
    return re.sub(r"\s+", " ", s).replace("|", "\\|").strip()


def format_tokens(n):
    if n < 100:
        return f"~{max(10, round(n, -1))}"
    if n < 1000:
        return f"~{round(n, -1)}"
    if n < 10000:
        k = round(n / 1000, 1)
        return f"~{int(k)}k" if k == int(k) else f"~{k}k"
    return f"~{round(n / 1000)}k"


def cost_cell(invoke, always_on):
    return f"{format_tokens(invoke)} / {format_tokens(always_on)}"


def parse_agents(raw):
    """Agent codes from a comma list; "✅ any" overrides the rest."""
    agents = [a.strip() for a in raw.split(",") if a.strip()]
    return ["✅ any"] if "✅ any" in agents else agents


def agents_cell(raw):
    return " · ".join(parse_agents(raw))


def validate_fields(category, agents_raw, maturity, trigger):
    """Validate enum fields; raise ValueError on any mismatch."""
    if category not in CATEGORIES:
        raise ValueError(f"unknown category: {category}")
    for agent in [a.strip() for a in agents_raw.split(",") if a.strip()]:
        if agent not in AGENT_CODES:
            raise ValueError(f"unknown agent code: {agent}")
    if maturity not in MATURITIES:
        raise ValueError(f"unknown maturity: {maturity}")
    if trigger not in TRIGGERS:
        raise ValueError(f"unknown trigger: {trigger}")


def build_row(name, description, trigger, agents, cost, maturity, license_id, last_edit, repo_name, repo_url):
    if not repo_url.startswith("https://github.com/"):
        raise ValueError(f"repo URL must start with https://github.com/: {repo_url}")
    return (
        f"| {clean_cell(name)} | {clean_cell(description)} | {clean_cell(trigger)} "
        f"| {clean_cell(agents)} | {cost} "
        f"| {clean_cell(maturity)} | {clean_cell(license_id)} "
        f"| {clean_cell(last_edit)} "
        f"| [{clean_cell(repo_name)}]({repo_url}) |"
    )


def split_section(text, category):
    """Return (before, section, after) for the '## <category>' section."""
    heading = f"## {category}"
    idx = text.find(heading + "\n")
    if idx == -1:
        raise ValueError(f"category not found in README: {category}")
    end = text.find("\n## ", idx + len(heading))
    end = len(text) if end == -1 else end + 1  # keep trailing newline in section
    return text[:idx], text[idx:end], text[end:]



def validate_name(name):
    if len(name) > 64 or not _NAME_RE.match(name):
        raise ValueError(f"invalid skill name (lowercase letters, digits and single hyphens): {name!r}")


def validate_skill(skill):
    missing = [f for f in FIELDS if f not in skill]
    if missing:
        raise ValueError(f"skill file missing fields {missing}: {skill.get('name')}")
    validate_name(skill["name"])
    validate_fields(skill["category"], ", ".join(skill["agents"]), skill["maturity"], skill["trigger"])
    cost = skill["cost"]
    if not (isinstance(cost.get("invoke"), int) and isinstance(cost.get("always_on"), int)
            and _MONTH_RE.match(cost.get("measured", ""))):
        raise ValueError(f"cost needs integer invoke/always_on and measured YYYY-MM: {skill['name']}")
    tags = skill["tags"]
    if not (isinstance(tags, list) and tags and len(set(tags)) == len(tags)
            and all(isinstance(t, str) and _NAME_RE.match(t) for t in tags)):
        raise ValueError(f"tags must be one or more distinct lowercase-hyphen words: {skill['name']}")
    if not _REPO_URL_RE.match(skill["repo"]["url"]):
        raise ValueError(f"repo URL must be https://github.com/<owner>/<repo>[/...]: {skill['name']}")
    # The monthly sweep fetches `source` in CI, so hand-written files must not point elsewhere.
    if skill["source"] is not None and not skill["source"].startswith("https://raw.githubusercontent.com/"):
        raise ValueError(f"source must be null or a raw.githubusercontent.com URL: {skill['name']}")
    if "relations" in skill:
        validate_relations(skill)
    kits = skill.get("kits")
    if "kits" in skill and not (isinstance(kits, list) and kits and len(set(kits)) == len(kits)
                                and all(isinstance(k, str) and _NAME_RE.match(k) for k in kits)):
        raise ValueError(f"kits must be a non-empty list of distinct kit names when present: {skill['name']}")
    if skill.get("skills_sh_page", False) is not False:
        raise ValueError(f"skills_sh_page may only be false, for a skill skills.sh has no page for: {skill['name']}")


def validate_relations(skill):
    relations = skill["relations"]
    if not (isinstance(relations, list) and relations):
        raise ValueError(f"relations must be a non-empty list when present: {skill['name']}")
    for r in relations:
        if not (isinstance(r, dict) and set(r) == {"skill", "kind", "reason"} and isinstance(r["skill"], str)
                and _NAME_RE.match(r["skill"]) and r["kind"] in RELATION_KINDS
                and isinstance(r["reason"], str) and r["reason"].strip()):
            raise ValueError(f"each relation needs skill, kind ({' or '.join(sorted(RELATION_KINDS))}) "
                             f"and a reason: {skill['name']}")
    targets = [r["skill"] for r in relations]
    if len(set(targets)) != len(targets):
        raise ValueError(f"relations name a skill more than once: {skill['name']}")


def load_tags(tags_file=TAGS_FILE):
    with open(tags_file) as f:
        tags = json.load(f)
    if tags != sorted(set(tags)) or not all(_NAME_RE.match(t) for t in tags):
        raise ValueError(f"{tags_file} must be a sorted list of distinct lowercase-hyphen words")
    return tags


def save_tags(tags, tags_file=TAGS_FILE):
    with open(tags_file, "w") as f:
        json.dump(sorted(set(tags)), f, indent=2)
        f.write("\n")


def closest_tags(tag, vocabulary, cutoff=0.6):
    return difflib.get_close_matches(tag, vocabulary, n=3, cutoff=cutoff)


def check_tags(skill, vocabulary):
    for tag in skill["tags"]:
        if tag not in vocabulary:
            hint = ", ".join(closest_tags(tag, vocabulary)) or "none close"
            raise ValueError(f"unknown tag {tag!r} in {skill['name']} (closest: {hint}); "
                             f"use an existing tag or add it to {TAGS_FILE}")


def skill_path(name, skills_dir=SKILLS_DIR):
    validate_name(name)
    return os.path.join(skills_dir, f"{name}.json")


def load_skills(skills_dir=SKILLS_DIR, tags_file=TAGS_FILE):
    vocabulary = load_tags(tags_file)
    skills = []
    for fn in sorted(os.listdir(skills_dir)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(skills_dir, fn)) as f:
            skill = json.load(f)
        validate_skill(skill)
        check_tags(skill, vocabulary)
        if fn != f"{skill['name']}.json":
            raise ValueError(f"file name must match the skill name: {fn} holds {skill['name']}")
        skills.append(skill)
    return skills


def save_skill(skill, skills_dir=SKILLS_DIR):
    validate_skill(skill)
    os.makedirs(skills_dir, exist_ok=True)
    with open(skill_path(skill["name"], skills_dir), "w") as f:
        json.dump({k: skill[k] for k in FIELDS + OPTIONAL_FIELDS if k in skill}, f, indent=2, ensure_ascii=False)
        f.write("\n")



def install_command(skill):
    """None when the skill has no SKILL.md for the skills CLI to install."""
    if not skill["source"]:
        return None
    owner_repo = "/".join(skill["repo"]["url"].split("/")[3:5])
    return f"npx skills add {owner_repo} --skill {skill['name']}"


def skills_sh_page(skill):
    """Where the skill's skills.sh page would be, whether or not skills.sh has one; None without a SKILL.md."""
    if not skill["source"]:
        return None
    owner_repo = "/".join(skill["repo"]["url"].split("/")[3:5])
    return f"https://www.skills.sh/{owner_repo}/{skill['name']}".lower()  # skills.sh lowercases ids


def skills_sh_url(skill):
    """The link shown for the skill's skills.sh page (installs and security audits), or None."""
    return None if skill.get("skills_sh_page") is False else skills_sh_page(skill)


def skill_row(skill):
    cost = skill["cost"]
    install = install_command(skill)
    row = build_row(
        skill["name"], skill["description"], skill["trigger"],
        agents_cell(", ".join(skill["agents"])), cost_cell(cost["invoke"], cost["always_on"]),
        skill["maturity"], skill["license"], skill["last_edit"],
        skill["repo"]["label"], skill["repo"]["url"],
    )
    return row + (f" `{install}` |" if install else " see repo |")


def render_table(skills):
    """A category's table, or the placeholder when it has no skills. The
    footnote shows the newest month any of its costs was measured."""
    if not skills:
        return PLACEHOLDER
    rows = "\n".join(skill_row(s) for s in sorted(skills, key=lambda s: s["name"]))
    measured = max(s["cost"]["measured"] for s in skills)
    return f"{TABLE_HEADER}\n{rows}\n\n{FOOTNOTE.format(measured)}"


def render_readme(text, skills):
    """Replace every category's table (or placeholder) with one rendered from
    `skills`. Everything else in the README is left as written."""
    by_category = {}
    for skill in skills:
        by_category.setdefault(skill["category"], []).append(skill)
    for category in sorted(CATEGORIES):
        before, section, after = split_section(text, category)
        table = render_table(by_category.get(category, []))
        # A function replacement, so backslashes in rows are not read as escapes.
        section, count = _TABLE_BLOCK_RE.subn(lambda _: table, section, count=1)
        if count != 1:
            raise ValueError(f"no skill table or placeholder under: {category}")
        text = before + section + after
    return text


def render_index(skills, kits=()):
    """`kits`: kit summaries (scripts/kits.py `summary`)."""
    tag_counts = {}
    for skill in skills:
        for tag in skill["tags"]:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    index = {
        "categories": sorted(CATEGORIES),
        "tags": dict(sorted(tag_counts.items())),
        "kits": list(kits),
        "skills": [dict({k: s[k] for k in FIELDS}, relations=s.get("relations", []), kits=s.get("kits", []),
                        install=install_command(s), skills_sh=skills_sh_url(s))
                   for s in sorted(skills, key=lambda s: s["name"])],
    }
    return json.dumps(index, indent=2, ensure_ascii=False) + "\n"
