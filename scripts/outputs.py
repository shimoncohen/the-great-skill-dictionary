"""Generated files: README tables, index.json, docs/graph.md, and the llms files agents read (llms.txt, the tag
index, one file per tag under llms/tags/ and one per starter kit under llms/kits/)."""
import os
import re

import kits as kitlib
from catalog import INDEX_FILE, README, format_tokens, install_command, load_skills, render_index, render_readme
from relations import GRAPH_FILE, links, links_text, render_graph

LLMS_FILE = "llms.txt"
LLMS_DIR = "llms"
TAGS_DIR = "llms/tags"
KITS_DIR = "llms/kits"
# The README's starter kits section, up to the next heading; everything in it is generated.
_KITS_SECTION_RE = re.compile(r"(^## Starter kits\n\n).*?(?=^## )", re.M | re.S)
RAW_BASE = "https://raw.githubusercontent.com/shimoncohen/the-great-skill-dictionary/main"
# A tag file over this many skills lists the tags its skills also carry instead, so no file an agent reads grows
# with the catalog.
SPLIT_AT = 100


def tag_counts(skills, exclude=()):
    counts = {}
    for skill in skills:
        for tag in skill["tags"]:
            if tag not in exclude:
                counts[tag] = counts.get(tag, 0) + 1
    return dict(sorted(counts.items()))


def plural(n):
    return f"{n} skill" + ("" if n == 1 else "s")


def llms_line(skill, related):
    install = install_command(skill)
    return (f"- [{skill['name']}]({skill['source'] or skill['repo']['url']}): {skill['description'].rstrip('.')}. "
            f"Category: {skill['category']}. Tags: {', '.join(skill['tags'])}. Maturity: {skill['maturity']}."
            + links_text(related.get(skill["name"], {}))
            + (f" Install: `{install}`" if install else ""))


def skill_lines(skills, related):
    return [llms_line(s, related) for s in sorted(skills, key=lambda s: s["name"])]


def render_llms(skills, summaries=()):
    counts = tag_counts(skills)
    lines = [
        "# The Great Skill Dictionary", "",
        "> A curated, graded catalog of agent skills (SKILL.md) for Claude Code, Codex, Gemini CLI, Copilot CLI "
        "and other Agent Skills clients. Each skill has a category, tags, maturity, token cost and an install command.",
        "",
        f"The catalog has {plural(len(skills))} under {len(counts)} tags. "
        "To find skills for a request, pick the 3 to 5 "
        f"tags below closest to it in meaning and read each one's file at `{RAW_BASE}/{TAGS_DIR}/<tag>.txt`. "
        "Skills found under several of the tags you picked are the strongest matches. "
        f"A tag with more than {SPLIT_AT} skills has a file that lists the other tags its skills carry: "
        "follow the one closest to the request. If nothing fits, try a few neighbouring tags.",
        "",
        f"Every field of every skill is in [index.json]({RAW_BASE}/{INDEX_FILE}). "
        "Install a skill with the `npx skills add` command shown next to it.",
        "",
    ]
    if summaries:
        lines += ["## Starter kits", "",
                  "A kit is a curated set of skills for one kind of work, with every install command. For a broad "
                  "request (setting up for frontend work, say), read the closest kit's file before the tags.", ""]
        lines += [f"- [{k['title']}]({RAW_BASE}/{KITS_DIR}/{k['name']}.txt): {k['description'].rstrip('.')}. "
                  f"{plural(len(k['skills']))}, {format_tokens(k['always_on'])} tokens always on." for k in summaries]
        lines.append("")
    lines += ["## Tags", ""]
    lines += [f"- {tag}: {n}" for tag, n in counts.items()]
    return "\n".join(lines) + "\n"


def tag_files(skills, path, related):
    """Yield (file path, content) for the skills carrying every tag in `path`, splitting by a further tag when the
    file would pass SPLIT_AT skills."""
    file_path = f"{TAGS_DIR}/{'/'.join(path)}.txt"
    lines = [f"# Skills tagged {' and '.join(path)}", ""]
    if len(skills) <= SPLIT_AT:
        yield file_path, "\n".join(lines + [f"{plural(len(skills))}:", ""] + skill_lines(skills, related)) + "\n"
        return
    counts = tag_counts(skills, exclude=path)
    rest = [s for s in skills if set(s["tags"]) <= set(path)]
    lines += [f"{plural(len(skills))}, too many for one file. Pick the tag below closest to the request and read "
              f"`{RAW_BASE}/{TAGS_DIR}/{'/'.join(path)}/<tag>.txt`.", ""]
    lines += [f"- {tag}: {n}" for tag, n in counts.items()]
    if rest:
        lines += ["", "## Skills with no other tag", ""] + skill_lines(rest, related)
    yield file_path, "\n".join(lines) + "\n"
    for tag in counts:
        yield from tag_files([s for s in skills if tag in s["tags"]], path + (tag,), related)


def kit_file(summary, titles, skills, related):
    by_name = {s["name"]: s for s in skills}
    lines = [f"# Starter kit: {summary['title']}", "", summary["description"], ""]
    parent = summary["extends"]
    if parent:
        lines += [f"It builds on the [{titles[parent]}]({RAW_BASE}/{KITS_DIR}/{parent}.txt) kit, "
                  "whose skills come first below and install with it.", ""]
    lines += [f"{plural(len(summary['skills']))}, {format_tokens(summary['always_on'])} tokens always on and "
              f"{format_tokens(summary['invoke'])} if every skill is invoked:", ""]
    lines += [llms_line(by_name[n], related) for n in summary["skills"]]
    lines += ["", "Install them all:", "", "```bash", *summary["install"], "```"]
    by_hand = [n for n in summary["skills"] if not install_command(by_name[n])]
    if by_hand:
        lines += ["", f"No install command for {', '.join(by_hand)}: follow the repository linked above."]
    return "\n".join(lines) + "\n"


def llms_outputs(skills, summaries=()):
    outputs = {LLMS_FILE: render_llms(skills, summaries)}
    related = links(skills)
    for tag in tag_counts(skills):
        outputs.update(tag_files([s for s in skills if tag in s["tags"]], (tag,), related))
    titles = {k["name"]: k["title"] for k in summaries}
    for summary in summaries:
        outputs[f"{KITS_DIR}/{summary['name']}.txt"] = kit_file(summary, titles, skills, related)
    return outputs


def kits_table(summaries):
    if not summaries:
        return "No starter kits yet.\n\n"
    lines = ["A kit is a set of skills for one kind of work, picked so they work together without overlap. A kit that "
             "builds on another includes that kit's skills, and its cost counts them. Each kit's file lists every "
             "install command.", "",
             "| Kit | For | Skills | Cost ~(invoke / always-on) |", "| --- | --- | --- | --- |"]
    for k in summaries:
        own = k["skills"]
        if k["extends"]:
            parent = next(p for p in summaries if p["name"] == k["extends"])
            own = [n for n in own if n not in parent["skills"]]
        skills = ", ".join(own) + (f", plus {parent['title']}'s" if k["extends"] else "")
        lines.append(f"| [{k['title']}]({KITS_DIR}/{k['name']}.txt) | {k['description'].rstrip('.')} | {skills} "
                     f"| {format_tokens(k['invoke'])} / {format_tokens(k['always_on'])} |")
    return "\n".join(lines) + "\n\n"


def render_kits_section(readme, summaries):
    """Replace the README's starter kits section; a README without one is left alone unless there are kits."""
    text, count = _KITS_SECTION_RE.subn(lambda m: m.group(1) + kits_table(summaries), readme, count=1)
    if not count and summaries:
        raise ValueError(f"{README} has no '## Starter kits' section followed by another heading")
    return text


def kit_summaries(skills):
    kits = kitlib.load_kits()
    problems = kitlib.check_kits(kits, skills)
    if problems:
        raise ValueError("starter kit problems:\n" + "\n".join(f"- {p}" for p in problems))
    return [kitlib.summary(k, kits, skills) for k in kits]


def unused_llms_files(outputs):
    found = []
    for root, _, files in os.walk(LLMS_DIR):
        found += [os.path.join(root, f) for f in files if os.path.join(root, f) not in outputs]
    return sorted(found)


def remove_empty_dirs(top):
    for root, _, _ in sorted(os.walk(top), key=lambda w: -len(w[0])):
        if not os.listdir(root):
            os.rmdir(root)


def write_outputs(check=False):
    """Render README tables, index.json and the llms files from skills/. Returns the files that were stale or are no
    longer generated; with `check` they are left as they are."""
    skills = load_skills()
    summaries = kit_summaries(skills)
    with open(README) as f:
        readme = f.read()
    outputs = {README: render_kits_section(render_readme(readme, skills), summaries),
               INDEX_FILE: render_index(skills, summaries), GRAPH_FILE: render_graph(skills),
               **llms_outputs(skills, summaries)}
    stale = []
    for path, content in outputs.items():
        current = open(path).read() if os.path.exists(path) else None
        if current == content:
            continue
        stale.append(path)
        if not check:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "w") as f:
                f.write(content)
    unused = unused_llms_files(outputs)
    if not check:
        for path in unused:
            os.remove(path)
        if os.path.isdir(LLMS_DIR):
            remove_empty_dirs(LLMS_DIR)
    return stale + unused
