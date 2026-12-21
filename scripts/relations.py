"""Relations between skills, shown from both sides: the labels on each skill's line in the tag files, and the graph
in docs/graph.md."""
import unicodedata
from urllib.parse import quote

GRAPH_FILE = "docs/graph.md"
# (label on the declaring skill's line, label on the other skill's line)
LABELS = {
    "pairs_with": ("Goes well with", "Goes well with"),
    "alternative_to": ("Alternatives", "Alternatives"),
    "replaces": ("Replaces", "Replaced by"),
    "requires": ("Requires", "Required by"),
}
LABEL_ORDER = ["Goes well with", "Alternatives", "Replaces", "Replaced by", "Requires", "Required by"]
EDGES = {
    "pairs_with": "---|pairs with|",
    "alternative_to": "-.-|alternative to|",
    "replaces": "-->|replaces|",
    "requires": "-->|requires|",
}


def links(skills):
    """{skill name: {label: set of skill names}}, with each relation entered at both of its ends."""
    found = {}
    for skill in skills:
        for r in skill.get("relations", []):
            forward, backward = LABELS[r["kind"]]
            found.setdefault(skill["name"], {}).setdefault(forward, set()).add(r["skill"])
            found.setdefault(r["skill"], {}).setdefault(backward, set()).add(skill["name"])
    return found


def links_text(named):
    return "".join(f" {label}: {', '.join(sorted(named[label]))}." for label in LABEL_ORDER if label in named)


def anchor(heading):
    # GitHub drops emoji and punctuation from heading anchors but keeps marks, so ☁️'s variation selector stays.
    kept = "".join(c for c in heading.lower() if c in " -_" or unicodedata.category(c)[0] in "LMN")
    return "#" + quote(kept.replace(" ", "-"))


def node(name):
    return f'{name.replace("-", "_")}["{name}"]'


def render_graph(skills):
    category = {s["name"]: s["category"] for s in skills}
    edges = {}
    for skill in sorted(skills, key=lambda s: s["name"]):
        for r in skill.get("relations", []):
            edge = f"    {node(skill['name'])} {EDGES[r['kind']]} {node(r['skill'])}"
            for c in {category[skill["name"]], category.get(r["skill"])} - {None}:
                edges.setdefault(c, []).append(edge)
    lines = ["# Skill graph", ""]
    lines += [f"- [{c}]({anchor(c)})" for c in sorted(edges)]
    lines += ["", "How listed skills relate, one graph per category. "
              "A relation between two categories appears in both. Solid lines join skills that go well together, "
              "dotted lines join alternatives, and arrows point from a skill to one it replaces or requires. "
              "Each skill's file declares its relations "
              "([relations.md](relations.md)); `generate` writes this page from them."]
    if not edges:
        lines += ["", "No skill declares a relation yet."]
    for c in sorted(edges):
        lines += ["", f"## {c}", "", "```mermaid", "graph LR", *edges[c], "```"]
    return "\n".join(lines) + "\n"
