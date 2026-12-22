import unittest
import json
import tempfile
import urllib.error
from unittest import mock
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
import catalog
import dictionary
import duplicates
import find
import kits
import outputs
import related
import relations
import skills_sh


class TestFrontmatter(unittest.TestCase):
    def test_parses_name_and_description(self):
        text = "---\nname: my-skill\ndescription: Does a thing well\n---\n\n# Body\ncontent"
        fm = dictionary.parse_frontmatter(text)
        self.assertEqual(fm["name"], "my-skill")
        self.assertEqual(fm["description"], "Does a thing well")

    def test_missing_frontmatter_raises(self):
        with self.assertRaises(ValueError):
            dictionary.parse_frontmatter("# Just a heading\nno frontmatter")

    def test_ignores_other_keys_and_colons_in_value(self):
        text = "---\nname: x\ndescription: Use when: always\nlicense: MIT\n---\nbody"
        fm = dictionary.parse_frontmatter(text)
        self.assertEqual(fm["description"], "Use when: always")

    def test_folded_scalar_description(self):
        text = "---\nname: x\ndescription: >-\n  line one\n  line two\n---\nbody"
        fm = dictionary.parse_frontmatter(text)
        self.assertEqual(fm["description"], "line one line two")

    def test_unquoted_value_keeps_a_closing_quotation(self):
        text = '---\nname: x\ndescription: Use for requests like "make a GIF."\n---\nbody'
        self.assertEqual(dictionary.parse_frontmatter(text)["description"], 'Use for requests like "make a GIF."')

    def test_quoted_value_loses_only_its_own_quotes(self):
        text = "---\nname: 'x'\ndescription: \"Say 'hi'\"\n---\nbody"
        fm = dictionary.parse_frontmatter(text)
        self.assertEqual((fm["name"], fm["description"]), ("x", "Say 'hi'"))

    def test_plain_scalar_continued_on_indented_lines(self):
        text = "---\nname: x\ndescription: line one\n  line two\n  line three\nlicense: MIT\n---\nbody"
        fm = dictionary.parse_frontmatter(text)
        self.assertEqual(fm["description"], "line one line two line three")
        self.assertEqual(fm["license"], "MIT")


class TestTokens(unittest.TestCase):
    def test_estimate_words_times_1_3(self):
        text = " ".join(["word"] * 1000)
        self.assertEqual(dictionary.estimate_tokens(text), 1300)

    def test_format_small_rounds_to_ten(self):
        self.assertEqual(catalog.format_tokens(143), "~140")

    def test_format_tokens_3_returns_ten(self):
        self.assertEqual(catalog.format_tokens(3), "~10")

    def test_format_k(self):
        self.assertEqual(catalog.format_tokens(2100), "~2.1k")
        self.assertEqual(catalog.format_tokens(2000), "~2k")
        self.assertEqual(catalog.format_tokens(12600), "~13k")

    def test_cost_cell(self):
        self.assertEqual(catalog.cost_cell(2100, 143), "~2.1k / ~140")


class TestUrls(unittest.TestCase):
    def test_blob_url_to_raw(self):
        self.assertEqual(
            dictionary.to_raw_url("https://github.com/o/r/blob/main/skills/x/SKILL.md"),
            "https://raw.githubusercontent.com/o/r/main/skills/x/SKILL.md",
        )

    def test_raw_url_passthrough(self):
        u = "https://raw.githubusercontent.com/o/r/main/SKILL.md"
        self.assertEqual(dictionary.to_raw_url(u), u)

    def test_repo_web_url(self):
        self.assertEqual(
            dictionary.repo_web_url("https://github.com/o/r/blob/main/skills/x/SKILL.md"),
            ("o/r", "https://github.com/o/r/tree/main/skills/x"),
        )

    def test_rejects_non_github(self):
        with self.assertRaises(ValueError):
            dictionary.to_raw_url("https://evil.example.com/SKILL.md")


class TestParseSkillUrl(unittest.TestCase):
    def test_valid_blob_url(self):
        dictionary.parse_skill_url("https://github.com/owner/repo/blob/main/skills/x/SKILL.md")

    def test_valid_raw_url(self):
        dictionary.parse_skill_url("https://raw.githubusercontent.com/owner/repo/main/SKILL.md")

    def assert_rejected(self, url):
        with self.assertRaises(ValueError):
            dictionary.parse_skill_url(url)

    def test_rejects_other_domains(self):
        self.assert_rejected("https://gitlab.com/o/r/blob/main/SKILL.md")
        self.assert_rejected("https://evil.example.com/SKILL.md")

    def test_rejects_lookalike_hosts(self):
        self.assert_rejected("https://github.com.evil.com/o/r/blob/main/SKILL.md")
        self.assert_rejected("https://notgithub.com/o/r/blob/main/SKILL.md")
        self.assert_rejected("https://github.com@evil.com/o/r/blob/main/SKILL.md")

    def test_rejects_http(self):
        self.assert_rejected("http://github.com/o/r/blob/main/SKILL.md")

    def test_accepts_any_markdown_filename_case_insensitive(self):
        dictionary.parse_skill_url("https://github.com/o/r/blob/main/skills/x/skill.md")
        dictionary.parse_skill_url("https://github.com/o/r/blob/main/my-skill.MD")
        dictionary.parse_skill_url("https://github.com/o/r/blob/main/README.md")

    def test_rejects_non_markdown_target(self):
        self.assert_rejected("https://github.com/o/r/tree/main/skills/x")
        self.assert_rejected("https://github.com/o/r/blob/main/SKILL.md.evil")
        self.assert_rejected("https://github.com/o/r/blob/main/script.py")
        self.assert_rejected("https://github.com/o/r/blob/SKILL.md")

    def test_rejects_path_traversal_and_empty_segments(self):
        self.assert_rejected("https://github.com/o/r/blob/main/../../x/SKILL.md")
        self.assert_rejected("https://github.com/o/r/blob/main//x/SKILL.md")
        self.assert_rejected("https://raw.githubusercontent.com/o/r/main/../SKILL.md")

    def test_rejects_query_fragment_and_encoding_tricks(self):
        self.assert_rejected("https://github.com/o/r/blob/main/SKILL.md?token=x")
        self.assert_rejected("https://github.com/o/r/blob/main/SKILL.md#frag")
        self.assert_rejected("https://github.com/o/r/blob/main/%2e%2e/SKILL.md")
        self.assert_rejected("https://github.com/o/r/blob/main/a b/SKILL.md")

    def test_rejects_bad_owner_or_repo(self):
        self.assert_rejected("https://github.com/o?x/r/blob/main/SKILL.md")
        self.assert_rejected("https://github.com/o/../blob/main/SKILL.md")
        self.assert_rejected("https://github.com/o/.git/blob/main/SKILL.md")

    def test_repo_web_url_any_markdown_name(self):
        self.assertEqual(
            dictionary.repo_web_url("https://github.com/o/r/blob/main/skills/x/my-skill.md"),
            ("o/r", "https://github.com/o/r/tree/main/skills/x"),
        )


class TestIssueBody(unittest.TestCase):
    BODY = (
        "### SKILL.md URL\n\nhttps://github.com/o/r/blob/main/SKILL.md\n\n"
        "### Category\n\n🧪 Testing\n\n"
        "### Agents tested\n\nCC, CX\n\n"
        "### Maturity\n\nstable\n\n"
        "### Trigger (optional — defaults to auto)\n\n_No response_\n"
    )

    def test_parse_fields(self):
        f = dictionary.parse_issue_body(self.BODY)
        self.assertEqual(f["SKILL.md URL"], "https://github.com/o/r/blob/main/SKILL.md")
        self.assertEqual(f["Category"], "🧪 Testing")
        self.assertIsNone(f["Trigger (optional — defaults to auto)"])

    def test_unanswered_dropdown_renders_as_None_string(self):
        body = "### Trigger (optional \u2014 defaults to auto)\n\nNone\n"
        f = dictionary.parse_issue_body(body)
        self.assertIsNone(f["Trigger (optional \u2014 defaults to auto)"])

    def test_agents_cell(self):
        self.assertEqual(catalog.agents_cell("CC, CX"), "CC · CX")
        self.assertEqual(catalog.agents_cell("✅ any"), "✅ any")
        self.assertEqual(catalog.agents_cell("✅ any, CC"), "✅ any")


SAMPLE_README = """# Title

## 🧪 Testing

Test authoring.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alpha | A | auto | ✅ any | ~1k / ~50 | stable | MIT | 2026-01-05 | [a/r](https://github.com/a/r/tree/main/skills/alpha) | `npx skills add a/r --skill alpha` |
| zeta | Z | auto | ✅ any | ~1k / ~50 | stable | MIT | 2026-01-05 | [z/r](https://github.com/z/r) | see repo |

*Token counts approximate, measured as of 2026-07.*

## 🔍 Research

Multi-source research.

No skills cataloged yet — [contribute](#contributing)!

## 📦 Skill Collections & Registries
"""


TWO_CATEGORIES = {"🧪 Testing", "🔍 Research"}


@mock.patch.object(catalog, "CATEGORIES", TWO_CATEGORIES)
class TestRenderReadme(unittest.TestCase):
    def skills(self):
        return [
            _skill("zeta", repo={"label": "z/r", "url": "https://github.com/z/r"}, description="Z", source=None),
            _skill("alpha"),
        ]

    def test_round_trip_matches_hand_written_readme(self):
        self.assertEqual(catalog.render_readme(SAMPLE_README, self.skills()), SAMPLE_README)

    def test_rows_sorted_by_name(self):
        out = catalog.render_readme(SAMPLE_README, [_skill("mid"), *self.skills()])
        names = [l.split("|")[1].strip() for l in out.splitlines()
                 if l.startswith("| ") and not l.startswith(("| Skill", "| ---"))]
        self.assertEqual(names, ["alpha", "mid", "zeta"])

    def test_footnote_is_newest_measured_month(self):
        newer = _skill("mid", cost={"invoke": 1, "always_on": 1, "measured": "2026-08"})
        out = catalog.render_readme(SAMPLE_README, [newer, *self.skills()])
        self.assertIn("measured as of 2026-08", out)
        self.assertNotIn("measured as of 2026-07", out)

    def test_empty_category_gets_placeholder_and_filled_one_a_table(self):
        out = catalog.render_readme(SAMPLE_README, [_skill("mid", category="🔍 Research")])
        testing = out.split("## 🧪 Testing")[1].split("## 🔍")[0]
        research = out.split("## 🔍 Research")[1].split("## 📦")[0]
        self.assertIn(catalog.PLACEHOLDER, testing)
        self.assertIn("| mid |", research)
        self.assertNotIn(catalog.PLACEHOLDER, research)

    def test_backslashes_in_cells_survive(self):
        out = catalog.render_readme(SAMPLE_README, [_skill(description="a | b \\d")])
        self.assertIn("| a \\| b \\d |", out)

    def test_missing_table_raises(self):
        with self.assertRaises(ValueError):
            catalog.render_readme(SAMPLE_README.replace(catalog.PLACEHOLDER, "text"), [])

    def test_note_inside_table_block_raises_instead_of_being_dropped(self):
        text = SAMPLE_README.replace("\n\n*Token counts", "\nA hand-written note.\n\n*Token counts", 1)
        with self.assertRaises(ValueError):
            catalog.render_readme(text, self.skills())

    def test_missing_category_heading_raises(self):
        with self.assertRaises(ValueError):
            catalog.render_readme(SAMPLE_README.replace("## 🔍 Research", "## Other"), [])


class TestSkillFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = os.path.join(self.tmp.name, "skills")
        self.tags_file = os.path.join(self.tmp.name, "tags.json")
        catalog.save_tags(["testing", "e2e"], self.tags_file)

    def load(self):
        return catalog.load_skills(self.dir, self.tags_file)

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_then_load_round_trip(self):
        skill = _skill(description="ünïcode")
        catalog.save_skill(skill, self.dir)
        self.assertEqual(self.load(), [skill])
        with open(os.path.join(self.dir, "alpha.json"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("ünïcode", text)
        self.assertTrue(text.endswith("}\n"))

    def test_saved_keys_in_field_order(self):
        skill = dict(reversed(list(_skill().items())))
        catalog.save_skill(skill, self.dir)
        with open(os.path.join(self.dir, "alpha.json")) as f:
            self.assertEqual(tuple(json.load(f)), catalog.FIELDS)

    def test_relations_saved_last_and_only_when_present(self):
        skill = _skill(relations=[_relation()])
        catalog.save_skill(skill, self.dir)
        with open(os.path.join(self.dir, "alpha.json")) as f:
            self.assertEqual(tuple(json.load(f)), (*catalog.FIELDS, "relations"))
        self.assertEqual(self.load(), [skill])

    def test_file_name_must_match_skill_name(self):
        catalog.save_skill(_skill(), self.dir)
        os.rename(os.path.join(self.dir, "alpha.json"), os.path.join(self.dir, "beta.json"))
        with self.assertRaises(ValueError):
            self.load()

    def test_unsafe_names_rejected_before_any_path_is_built(self):
        for name in ("../evil", "a/b", "Upper", "a--b", "-a", "a-", "", "a" * 65, "a.json"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                catalog.skill_path(name, self.dir)

    def test_spec_names_accepted(self):
        for name in ("a", "pdf-tools", "v2-skill", "a" * 64):
            catalog.skill_path(name, self.dir)

    def test_invalid_skill_fields_rejected(self):
        bad = {
            "missing field": {k: v for k, v in _skill().items() if k != "source"},
            "category": _skill(category="🚀 Nope"),
            "agent": _skill(agents=["ZZ"]),
            "cost type": _skill(cost={"invoke": "1k", "always_on": 1, "measured": "2026-07"}),
            "month": _skill(cost={"invoke": 1, "always_on": 1, "measured": "July"}),
            "repo host": _skill(url="https://evil.com/o/r"),
            "repo without name": _skill(url="https://github.com/o"),
            "source host": _skill(source="file:///etc/passwd"),
            "no tags": _skill(tags=[]),
            "repeated tag": _skill(tags=["testing", "testing"]),
            "tag format": _skill(tags=["Has Space"]),
            "empty relations": _skill(relations=[]),
            "relation kind": _skill(relations=[_relation(kind="similar")]),
            "retired relation kind": _skill(relations=[_relation(kind="complements")]),
            "relation without reason": _skill(relations=[_relation(reason=" ")]),
            "relation extra key": _skill(relations=[dict(_relation(), note="x")]),
            "relation target name": _skill(relations=[_relation(skill="../evil")]),
            "repeated relation": _skill(relations=[_relation(), _relation()]),
        }
        for label, skill in bad.items():
            with self.subTest(label), self.assertRaises(ValueError):
                catalog.validate_skill(skill)

    def test_every_relation_kind_is_accepted(self):
        for kind in ("pairs_with", "alternative_to", "replaces", "requires"):
            with self.subTest(kind):
                catalog.validate_skill(_skill(relations=[_relation(kind=kind)]))


@mock.patch.object(catalog, "CATEGORIES", TWO_CATEGORIES)
class TestCommandsOnSkillFiles(unittest.TestCase):
    ISSUE = (
        "### SKILL.md URL\n\nhttps://github.com/a/r/blob/main/skills/alpha/SKILL.md\n\n"
        "### Category\n\n🔍 Research\n\n"
        "### Agents tested\n\nCC, CX\n\n"
        "### Maturity\n\nbeta\n\n"
        "### Trigger (optional — defaults to auto)\n\n_No response_\n\n"
        "### Tags\n\nTesting, brand-new\n"
    )

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = os.getcwd()
        os.chdir(self.tmp.name)
        with open("README.md", "w") as f:
            f.write(SAMPLE_README)
        with open("issue.md", "w") as f:
            f.write(self.ISSUE)
        catalog.save_tags(["security", "testing"])
        self.addCleanup(os.chdir, self.cwd)
        self.addCleanup(self.tmp.cleanup)
        for name, value in {
            "ensure_repo_exists": lambda r: {},
            "detect_license": lambda r: "MIT",
            "last_edit_from_commits": lambda *a: "2026-12-01",
            "fetch": lambda u: "---\nname: mid\ndescription: Does  things.\n---\nbody",
            "_write_github_output": lambda **kv: None,
        }.items():
            patcher = mock.patch.object(dictionary, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def readme(self):
        with open("README.md") as f:
            return f.read()

    def test_generate_check_fails_on_stale_readme_and_writes_nothing(self):
        catalog.save_skill(_skill("mid"))
        with self.assertRaises(SystemExit):
            dictionary.cmd_generate(check=True)
        self.assertEqual(self.readme(), SAMPLE_README)

    def test_generate_writes_tables_from_skill_files(self):
        catalog.save_skill(_skill("mid"))
        dictionary.cmd_generate(check=False)
        self.assertIn("| mid |", self.readme())
        dictionary.cmd_generate(check=True)

    def test_generate_check_fails_when_only_the_index_is_stale(self):
        catalog.save_skill(_skill("mid"))
        dictionary.cmd_generate(check=False)
        with open("index.json", "w") as f:
            f.write("{}\n")
        with self.assertRaises(SystemExit):
            dictionary.cmd_generate(check=True)
        with open("index.json") as f:
            self.assertEqual(f.read(), "{}\n")

    def test_add_writes_index_and_llms(self):
        dictionary.cmd_add("issue.md", "2026-12")
        with open("index.json") as f:
            index = json.load(f)
        self.assertEqual([s["name"] for s in index["skills"]], ["mid"])
        self.assertEqual(index["skills"][0]["install"], "npx skills add a/r --skill mid")
        with open("llms.txt") as f:
            self.assertIn("- brand-new: 1\n", f.read())
        with open("llms/tags/brand-new.txt") as f:
            self.assertIn("- [mid](https://raw.githubusercontent.com/a/r/main/skills/alpha/SKILL.md): Does things.",
                          f.read())

    def test_add_puts_the_skill_in_the_kits_it_fits(self):
        with open("README.md", "w") as f:
            f.write(SAMPLE_README.replace("# Title\n\n", "# Title\n\n## Starter kits\n\n"))
        os.makedirs("kits")
        for kit in (_kit("web", tags=["testing"]), _kit("sec", tags=["security"])):
            with open(f"kits/{kit['name']}.json", "w") as f:
                json.dump(kit, f)
        catalog.save_skill(_skill("alpha", kits=["web", "sec"], tags=["testing", "security"]))
        dictionary.cmd_add("issue.md", "2026-12")
        with open("skills/mid.json") as f:
            self.assertEqual(json.load(f)["kits"], ["web"])
        with open("llms/kits/web.txt") as f:
            self.assertIn("- [mid](", f.read())

    def test_add_without_a_fitting_kit_writes_no_kits_field(self):
        dictionary.cmd_add("issue.md", "2026-12")
        with open("skills/mid.json") as f:
            self.assertNotIn("kits", json.load(f))

    def test_a_tag_no_skill_uses_stays_in_the_vocabulary_but_not_in_the_llms_files(self):
        catalog.save_skill(_skill("mid"))
        dictionary.cmd_generate(check=False)
        self.assertEqual(catalog.load_tags(), ["security", "testing"])
        with open("llms.txt") as f:
            self.assertNotIn("security", f.read())
        self.assertFalse(os.path.exists("llms/tags/security.txt"))

    def test_generate_removes_tag_files_and_folders_no_skill_uses(self):
        catalog.save_skill(_skill("mid"))
        os.makedirs("llms/tags/old-tag")
        with open("llms/tags/old-tag/other.txt", "w") as f:
            f.write("stale\n")
        with self.assertRaises(SystemExit):
            dictionary.cmd_generate(check=True)
        self.assertTrue(os.path.exists("llms/tags/old-tag/other.txt"))
        dictionary.cmd_generate(check=False)
        self.assertEqual(os.listdir("llms/tags"), ["testing.txt"])
        dictionary.cmd_generate(check=True)

    def test_add_writes_skill_file_and_readme_row(self):
        dictionary.cmd_add("issue.md", "2026-12")
        skill = catalog.load_skills()[0]
        self.assertEqual(skill["description"], "Does things")
        self.assertEqual(skill["agents"], ["CC", "CX"])
        self.assertEqual(skill["tags"], ["testing", "brand-new"])
        self.assertEqual(catalog.load_tags(), ["brand-new", "security", "testing"])
        self.assertEqual(skill["source"], "https://raw.githubusercontent.com/a/r/main/skills/alpha/SKILL.md")
        research = self.readme().split("## 🔍 Research")[1]
        self.assertIn("| mid | Does things | auto | CC · CX |", research)
        self.assertIn("measured as of 2026-12", research)

    def test_add_rejects_tag_close_to_an_existing_one(self):
        with open("issue.md", "w") as f:
            f.write(self.ISSUE.replace("Testing, brand-new", "testng"))
        with self.assertRaisesRegex(ValueError, "did you mean testing"):
            dictionary.cmd_add("issue.md", "2026-12")
        self.assertEqual(catalog.load_tags(), ["security", "testing"])

    def test_add_malformed_tag_leaves_vocabulary_unchanged(self):
        with open("issue.md", "w") as f:
            f.write(self.ISSUE.replace("Testing, brand-new", "two words"))
        with self.assertRaises(ValueError):
            dictionary.cmd_add("issue.md", "2026-12")
        self.assertEqual(catalog.load_tags(), ["security", "testing"])

    def test_add_without_tags_raises(self):
        with open("issue.md", "w") as f:
            f.write(self.ISSUE.replace("Testing, brand-new", "_No response_"))
        with self.assertRaises(ValueError):
            dictionary.cmd_add("issue.md", "2026-12")

    def test_add_duplicate_name_raises(self):
        catalog.save_skill(_skill("mid"))
        with self.assertRaises(ValueError):
            dictionary.cmd_add("issue.md", "2026-12")

    def test_add_unsafe_frontmatter_name_raises_before_writing(self):
        with mock.patch.object(dictionary, "fetch", lambda u: "---\nname: ../../x\ndescription: d\n---\n"):
            with self.assertRaises(ValueError):
                dictionary.cmd_add("issue.md", "2026-12")
        self.assertFalse(os.path.exists("skills"))


class TestTags(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tags_file = os.path.join(self.tmp.name, "tags.json")

    def test_unknown_tag_names_the_closest_ones(self):
        with self.assertRaisesRegex(ValueError, "closest: testing"):
            catalog.check_tags(_skill(tags=["testng"]), ["testing", "security"])

    def test_save_sorts_and_dedupes(self):
        catalog.save_tags(["b", "a", "b"], self.tags_file)
        self.assertEqual(catalog.load_tags(self.tags_file), ["a", "b"])

    def test_unsorted_or_malformed_vocabulary_rejected(self):
        for tags in (["b", "a"], ["a", "a"], ["Bad Tag"]):
            with self.subTest(tags=tags):
                with open(self.tags_file, "w") as f:
                    json.dump(tags, f)
                with self.assertRaises(ValueError):
                    catalog.load_tags(self.tags_file)

    def test_skill_with_unknown_tag_fails_to_load(self):
        catalog.save_tags(["security"], self.tags_file)
        catalog.save_skill(_skill(), self.tmp.name)
        with self.assertRaises(ValueError):
            catalog.load_skills(self.tmp.name, self.tags_file)


class TestCategoryLists(unittest.TestCase):
    def test_issue_form_offers_exactly_the_catalog_categories(self):
        form = os.path.join(os.path.dirname(__file__), "..", ".github", "ISSUE_TEMPLATE", "skill-submission.yml")
        with open(form, encoding="utf-8") as f:
            block = f.read().split("id: category", 1)[1].split("validations:", 1)[0]
        options = {line.strip()[2:] for line in block.splitlines() if line.strip().startswith("- ")}
        self.assertEqual(options, catalog.CATEGORIES)


class TestParseAgents(unittest.TestCase):
    def test_list_and_any_override(self):
        self.assertEqual(catalog.parse_agents("CC, CX"), ["CC", "CX"])
        self.assertEqual(catalog.parse_agents("✅ any, CC"), ["✅ any"])


class TestCleanCell(unittest.TestCase):
    def test_pipe_escaped_and_newline_collapsed(self):
        self.assertEqual(catalog.clean_cell("a |\nb"), "a \\| b")

    def test_strips_leading_trailing_whitespace(self):
        self.assertEqual(catalog.clean_cell("  hello  "), "hello")

    def test_multiple_spaces_collapsed(self):
        self.assertEqual(catalog.clean_cell("a  b   c"), "a b c")


class TestBuildRowCleaning(unittest.TestCase):
    def test_description_cleaned(self):
        row = catalog.build_row(
            "skill", "x | y\nz", "auto", "✅ any", "~1k / ~10", "stable", "MIT",
            "2026-07-11", "o/r", "https://github.com/o/r",
        )
        self.assertIn("x \\| y z", row)
        self.assertIn("| 2026-07-11 |", row)

    def test_non_github_url_raises(self):
        with self.assertRaises(ValueError):
            catalog.build_row(
                "skill", "desc", "auto", "✅ any", "~1k / ~10", "stable", "MIT",
                "2026-07-11", "o/r", "https://evil.com/o/r",
            )


class TestValidateFields(unittest.TestCase):
    def test_bad_category_raises(self):
        with self.assertRaises(ValueError):
            catalog.validate_fields("🚀 Nope", "CC", "stable", "auto")

    def test_bad_agent_raises(self):
        with self.assertRaises(ValueError):
            catalog.validate_fields("🧪 Testing", "ZZ", "stable", "auto")

    def test_bad_maturity_raises(self):
        with self.assertRaises(ValueError):
            catalog.validate_fields("🧪 Testing", "CC", "legacy", "auto")

    def test_bad_trigger_raises(self):
        with self.assertRaises(ValueError):
            catalog.validate_fields("🧪 Testing", "CC", "stable", "weekly")

    def test_valid_fields_no_raise(self):
        catalog.validate_fields("🧪 Testing", "CC, CX", "stable", "auto")


SAMPLE_COLLECTIONS = """## 📦 Skill Collections & Registries

Intro text.

### Collections

| Repo | Description | Stars | License | Last edit | Link |
| --- | --- | --- | --- | --- | --- |
| a/alpha | First | ![Stars](https://img.shields.io/github/stars/a/alpha?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/a/alpha?style=flat-square&label=) | [GitHub](https://github.com/a/alpha) |
| z/zeta | Last | ![Stars](https://img.shields.io/github/stars/z/zeta?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/z/zeta?style=flat-square&label=) | [GitHub](https://github.com/z/zeta) |

*Footnote.*

### Registries & lists

| Name | Type | Stars | Last edit | Link |
| --- | --- | --- | --- | --- |
| alist (a) | awesome-list | ![Stars](https://img.shields.io/github/stars/a/alist?style=flat-square&label=%E2%AD%90) | ![Last commit](https://img.shields.io/github/last-commit/a/alist?style=flat-square&label=) | [GitHub](https://github.com/a/alist) |
| WebHub | marketplace | — | — | [webhub.example](https://webhub.example/) |

## Contributing
"""


class TestParseRepoUrl(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(dictionary.parse_repo_url("https://github.com/owner/repo"), ("owner", "repo"))
        self.assertEqual(dictionary.parse_repo_url("https://github.com/owner/repo/"), ("owner", "repo"))

    def assert_rejected(self, url):
        with self.assertRaises(ValueError):
            dictionary.parse_repo_url(url)

    def test_rejects_extra_path(self):
        self.assert_rejected("https://github.com/o/r/tree/main")
        self.assert_rejected("https://github.com/o")

    def test_rejects_non_github(self):
        self.assert_rejected("https://gitlab.com/o/r")
        self.assert_rejected("https://github.com.evil.com/o/r")
        self.assert_rejected("https://github.com@evil.com/o/r")

    def test_rejects_http_query_fragment(self):
        self.assert_rejected("http://github.com/o/r")
        self.assert_rejected("https://github.com/o/r?tab=stars")
        self.assert_rejected("https://github.com/o/r#readme")

    def test_rejects_bad_names(self):
        self.assert_rejected("https://github.com/o/r.git")
        self.assert_rejected("https://github.com/o/..")
        self.assert_rejected("https://github.com/o?x/r")


def _http_error(code):
    return urllib.error.HTTPError("https://api.github.com/repos/o/r", code, "err", None, None)


class TestEnsureRepoExists(unittest.TestCase):
    def test_existing_repo_no_raise(self):
        dictionary.ensure_repo_exists("o/r", fetcher=lambda u: "{}")

    def test_404_raises_value_error(self):
        def fetcher(u):
            raise _http_error(404)
        with self.assertRaises(ValueError):
            dictionary.ensure_repo_exists("o/ghost", fetcher=fetcher)

    def test_other_http_errors_propagate(self):
        # Rate limit / outage must fail the workflow, not read as "not found"
        def fetcher(u):
            raise _http_error(403)
        with self.assertRaises(urllib.error.HTTPError):
            dictionary.ensure_repo_exists("o/r", fetcher=fetcher)

    def test_queries_repos_api(self):
        seen = []
        dictionary.ensure_repo_exists("o/r", fetcher=lambda u: seen.append(u) or "{}")
        self.assertEqual(seen, ["https://api.github.com/repos/o/r"])

    def test_returns_parsed_metadata(self):
        data = dictionary.ensure_repo_exists(
            "o/r", fetcher=lambda u: '{"stargazers_count": 1234}')
        self.assertEqual(data["stargazers_count"], 1234)


class TestAutomergeEligible(unittest.TestCase):
    def test_enough_stars_plain_description(self):
        self.assertTrue(dictionary.automerge_eligible(1000, "Plain prose description"))

    def test_below_threshold_rejected(self):
        self.assertFalse(dictionary.automerge_eligible(999, "Plain prose"))

    def test_no_description_ok(self):
        # Registries have no free-text description
        self.assertTrue(dictionary.automerge_eligible(5000, None))

    def test_markdown_and_html_rejected(self):
        # Auto-merge publishes the description unreviewed; anything beyond
        # plain prose must wait for a maintainer.
        for desc in (
            "See https://evil.example",
            "a [link](https://x)",
            "an ![image](https://x/i.png)",
            "raw <img src=x>",
            "code `span`",
        ):
            self.assertFalse(dictionary.automerge_eligible(5000, desc), desc)


class TestDetectLicense(unittest.TestCase):
    def test_spdx_id_returned(self):
        fetcher = lambda u: '{"license": {"spdx_id": "MIT"}}'
        self.assertEqual(dictionary.detect_license("o/r", fetcher=fetcher), "MIT")

    def test_noassertion_becomes_dash(self):
        fetcher = lambda u: '{"license": {"spdx_id": "NOASSERTION"}}'
        self.assertEqual(dictionary.detect_license("o/r", fetcher=fetcher), "—")

    def test_404_means_no_license(self):
        def fetcher(u):
            raise _http_error(404)
        self.assertEqual(dictionary.detect_license("o/r", fetcher=fetcher), "—")

    def test_other_http_errors_propagate(self):
        # Rate limit must fail the workflow, not silently mint "—"
        def fetcher(u):
            raise _http_error(403)
        with self.assertRaises(urllib.error.HTTPError):
            dictionary.detect_license("o/r", fetcher=fetcher)


class TestLastEdit(unittest.TestCase):
    COMMITS = '[{"commit": {"committer": {"date": "2026-07-03T12:34:56Z"}}}]'

    def test_commit_date_returned(self):
        self.assertEqual(
            dictionary.last_edit_from_commits("o/r", "main", "skills/x", fetcher=lambda u: self.COMMITS),
            "2026-07-03",
        )

    def test_query_includes_ref_and_path(self):
        seen = []
        dictionary.last_edit_from_commits("o/r", "main", "skills/x",
                                          fetcher=lambda u: seen.append(u) or self.COMMITS)
        self.assertEqual(seen, ["https://api.github.com/repos/o/r/commits?per_page=1&sha=main&path=skills/x"])

    def test_root_skill_omits_path(self):
        seen = []
        dictionary.last_edit_from_commits("o/r", "main", "",
                                          fetcher=lambda u: seen.append(u) or self.COMMITS)
        self.assertEqual(seen, ["https://api.github.com/repos/o/r/commits?per_page=1&sha=main"])

    def test_no_commits_means_dash(self):
        self.assertEqual(dictionary.last_edit_from_commits("o/r", "main", "x", fetcher=lambda u: "[]"), "—")

    def test_404_means_dash(self):
        def fetcher(u):
            raise _http_error(404)
        self.assertEqual(dictionary.last_edit_from_commits("o/r", "gone", "x", fetcher=fetcher), "—")

    def test_other_http_errors_propagate(self):
        def fetcher(u):
            raise _http_error(403)
        with self.assertRaises(urllib.error.HTTPError):
            dictionary.last_edit_from_commits("o/r", "main", "x", fetcher=fetcher)

def _skill(name="alpha", url="https://github.com/a/r/tree/main/skills/alpha", **over):
    skill = {
        "name": name, "description": "A", "category": "🧪 Testing", "tags": ["testing"], "trigger": "auto",
        "agents": ["✅ any"], "maturity": "stable", "license": "MIT", "last_edit": "2026-01-05",
        "cost": {"invoke": 1000, "always_on": 50, "measured": "2026-07"},
        "repo": {"label": "a/r", "url": url}, "source": "https://raw.githubusercontent.com/a/r/main/SKILL.md",
    }
    skill.update(over)
    return skill


def _relation(skill="beta", kind="pairs_with", reason="Each does something the other does not."):
    return {"skill": skill, "kind": kind, "reason": reason}


class TestRefreshLastEdits(unittest.TestCase):
    def fake_fetch(self, url):
        if "/commits?" not in url:
            raise AssertionError(f"refresh should only hit the commits API, got: {url}")
        return '[{"commit": {"committer": {"date": "2026-07-08T00:00:00Z"}}}]'

    def test_tree_link_uses_commit_date_of_its_path(self):
        seen = []
        skills = [_skill()]
        dictionary.refresh_last_edits(skills, fetcher=lambda u: seen.append(u) or self.fake_fetch(u))
        self.assertEqual(skills[0]["last_edit"], "2026-07-08")
        self.assertEqual(seen, ["https://api.github.com/repos/a/r/commits?per_page=1&sha=main&path=skills/alpha"])

    def test_bare_repo_link_skipped(self):
        skills = [_skill(url="https://github.com/z/r")]
        dictionary.refresh_last_edits(skills, fetcher=self.fake_fetch)
        self.assertEqual(skills[0]["last_edit"], "2026-01-05")

    def test_lookup_failure_leaves_skill_unchanged(self):
        def fetcher(u):
            raise _http_error(403)
        skills = [_skill()]
        dictionary.refresh_last_edits(skills, fetcher=fetcher)
        self.assertEqual(skills[0]["last_edit"], "2026-01-05")

    def test_unexpected_errors_propagate(self):
        def fetcher(u):
            raise RuntimeError("bug, not an API failure")
        with self.assertRaises(RuntimeError):
            dictionary.refresh_last_edits([_skill()], fetcher=fetcher)


class TestRemeasureSkills(unittest.TestCase):
    SKILL_MD = "---\nname: alpha\ndescription: A\n---\n" + ("w " * 2000)

    def test_changed_cost_updates_cost_and_month(self):
        skills = [_skill()]
        dictionary.remeasure_skills(skills, "2026-09", fetcher=lambda u: self.SKILL_MD)
        self.assertEqual(catalog.cost_cell(skills[0]["cost"]["invoke"], skills[0]["cost"]["always_on"]), "~2.6k / ~10")
        self.assertEqual(skills[0]["cost"]["measured"], "2026-09")

    def test_same_rendered_cost_keeps_old_month(self):
        skills = [_skill(cost={"invoke": 2610, "always_on": 3, "measured": "2026-07"})]
        dictionary.remeasure_skills(skills, "2026-09", fetcher=lambda u: self.SKILL_MD)
        self.assertEqual(skills[0]["cost"], {"invoke": 2610, "always_on": 3, "measured": "2026-07"})

    def test_fetch_failure_skipped(self):
        def fetcher(u):
            raise _http_error(404)
        skills = [_skill()]
        dictionary.remeasure_skills(skills, "2026-09", fetcher=fetcher)
        self.assertEqual(skills[0]["cost"]["measured"], "2026-07")

    def test_bad_frontmatter_skipped(self):
        skills = [_skill()]
        dictionary.remeasure_skills(skills, "2026-09", fetcher=lambda u: "no frontmatter")
        self.assertEqual(skills[0]["cost"]["measured"], "2026-07")

    def test_skill_without_source_not_fetched(self):
        def fetcher(u):
            raise AssertionError("must not fetch")
        dictionary.remeasure_skills([_skill(source=None)], "2026-09", fetcher=fetcher)


class TestStarsBadge(unittest.TestCase):
    def test_badge(self):
        self.assertEqual(
            dictionary.stars_badge("o/r"),
            "![Stars](https://img.shields.io/github/stars/o/r?style=flat-square&label=%E2%AD%90)",
        )

    def test_last_edit_badge(self):
        self.assertEqual(
            dictionary.last_edit_badge("o/r"),
            "![Last commit](https://img.shields.io/github/last-commit/o/r?style=flat-square&label=)",
        )


class TestBuildCollectionRows(unittest.TestCase):
    def test_collection_row_shape(self):
        row = dictionary.build_collection_row("o/r", "Does | things", "MIT")
        self.assertEqual(
            row,
            "| o/r | Does \\| things "
            "| ![Stars](https://img.shields.io/github/stars/o/r?style=flat-square&label=%E2%AD%90) "
            "| MIT "
            "| ![Last commit](https://img.shields.io/github/last-commit/o/r?style=flat-square&label=) "
            "| [GitHub](https://github.com/o/r) |",
        )

    def test_registry_row_shape(self):
        row = dictionary.build_registry_row("r (o)", "registry", "o/r")
        self.assertEqual(
            row,
            "| r (o) | registry "
            "| ![Stars](https://img.shields.io/github/stars/o/r?style=flat-square&label=%E2%AD%90) "
            "| ![Last commit](https://img.shields.io/github/last-commit/o/r?style=flat-square&label=) "
            "| [GitHub](https://github.com/o/r) |",
        )


class TestInsertCollectionRow(unittest.TestCase):
    def test_sorted_insert_collections(self):
        row = dictionary.build_collection_row("m/mid", "Mid", "MIT")
        out = dictionary.insert_collection_row(SAMPLE_COLLECTIONS, "Collections", row, "m/mid")
        section = out.split("### Collections")[1].split("### Registries")[0]
        names = [l.split("|")[1].strip() for l in section.splitlines()
                 if l.startswith("| ") and not l.startswith(("| Repo |", "| ---"))]
        self.assertEqual(names, ["a/alpha", "m/mid", "z/zeta"])

    def test_insert_does_not_leak_into_registries(self):
        row = dictionary.build_collection_row("zz/last", "Last of all", "MIT")
        out = dictionary.insert_collection_row(SAMPLE_COLLECTIONS, "Collections", row, "zz/last")
        self.assertLess(out.find("| zz/last |"), out.find("### Registries & lists"))

    def test_sorted_insert_registries(self):
        row = dictionary.build_registry_row("blist (b)", "registry", "b/blist")
        out = dictionary.insert_collection_row(SAMPLE_COLLECTIONS, "Registries & lists", row, "blist (b)")
        section = out.split("### Registries & lists")[1].split("## Contributing")[0]
        names = [l.split("|")[1].strip() for l in section.splitlines()
                 if l.startswith("| ") and not l.startswith(("| Name |", "| ---"))]
        self.assertEqual(names, ["alist (a)", "blist (b)", "WebHub"])

    def test_seeds_empty_table_after_separator(self):
        empty = (
            "## 📦 Skill Collections & Registries\n\n"
            "### Plugin marketplaces\n\n"
            "| Repo | Description | Stars | License | Last edit | Link |\n"
            "| --- | --- | --- | --- | --- | --- |\n\n"
            "## Contributing\n"
        )
        row = dictionary.build_collection_row("o/first", "First plugin", "MIT")
        out = dictionary.insert_collection_row(empty, "Plugin marketplaces", row, "o/first")
        self.assertIn("| --- | --- | --- | --- | --- | --- |\n| o/first |", out)
        # blank line + next heading preserved, no row lost
        self.assertIn("| [GitHub](https://github.com/o/first) |\n\n## Contributing", out)

    def test_duplicate_raises(self):
        row = dictionary.build_collection_row("a/alpha", "Dup", "MIT")
        with self.assertRaises(ValueError):
            dictionary.insert_collection_row(SAMPLE_COLLECTIONS, "Collections", row, "a/alpha")

    def test_duplicate_case_insensitive(self):
        row = dictionary.build_collection_row("A/Alpha", "Dup", "MIT")
        with self.assertRaises(ValueError):
            dictionary.insert_collection_row(SAMPLE_COLLECTIONS, "Collections", row, "A/Alpha")

    def test_unknown_table_raises(self):
        with self.assertRaises(ValueError):
            dictionary.insert_collection_row(SAMPLE_COLLECTIONS, "Nope", "| x |", "x")

    def test_missing_heading_raises(self):
        with self.assertRaises(ValueError):
            dictionary.insert_collection_row("# Empty\n", "Collections", "| x |", "x")

    def test_preserves_blank_lines_around_table(self):
        row = dictionary.build_collection_row("m/mid", "Mid", "MIT")
        out = dictionary.insert_collection_row(SAMPLE_COLLECTIONS, "Collections", row, "m/mid")
        self.assertIn("*Footnote.*\n\n### Registries & lists", out)
        self.assertEqual(out.replace(row + "\n", ""), SAMPLE_COLLECTIONS)


class TestCheckReadme(unittest.TestCase):
    TEXT = (
        "- [🧪 Testing](#-testing)\n\n"
        "## 🧪 Testing\n\n"
        "See [CONTRIBUTING.md](CONTRIBUTING.md) and [repo](https://github.com/o/r) "
        "and ![badge](https://img.shields.io/x) and [issue](../../issues/new) and [top](#top).\n"
    )

    def _check(self, text, url_ok=lambda u: True, file_exists=lambda p: True):
        # Restrict CATEGORIES to the one used in TEXT for focused assertions
        orig = dictionary.CATEGORIES
        dictionary.CATEGORIES = {"🧪 Testing"}
        try:
            return dictionary.check_readme_text(text, url_ok, file_exists)
        finally:
            dictionary.CATEGORIES = orig

    def test_extracts_link_and_image_urls_only(self):
        self.assertEqual(
            dictionary.readme_urls(self.TEXT),
            ["https://github.com/o/r", "https://img.shields.io/x"],
        )

    def test_local_links_skip_anchors_and_web_paths(self):
        self.assertEqual(dictionary.readme_local_links(self.TEXT), ["CONTRIBUTING.md"])

    def test_clean_readme_no_problems(self):
        self.assertEqual(self._check(self.TEXT), [])

    def test_missing_heading_reported(self):
        text = self.TEXT.replace("## 🧪 Testing", "## 🧪 Renamed")
        self.assertIn("missing category heading: 🧪 Testing", self._check(text))

    def test_missing_toc_entry_reported(self):
        text = self.TEXT.replace("- [🧪 Testing](#-testing)\n\n", "")
        self.assertIn("missing TOC entry: 🧪 Testing", self._check(text))

    def test_broken_url_reported(self):
        problems = self._check(self.TEXT, url_ok=lambda u: "shields" not in u)
        self.assertEqual(problems, ["broken link: https://img.shields.io/x"])

    def test_missing_local_target_reported(self):
        problems = self._check(self.TEXT, file_exists=lambda p: False)
        self.assertEqual(problems, ["missing local link target: CONTRIBUTING.md"])


class TestUrlOk(unittest.TestCase):
    """_url_ok reports a link broken only on a definitive-dead signal; rate
    limits, outages, bot blocks, and network flakes are treated as reachable
    so the link check never fails a PR on transient noise."""

    def _urlopen_raising(self, exc):
        def _open(req, timeout=None):
            raise exc
        return _open

    def _http_error(self, code):
        return urllib.error.HTTPError("http://x", code, "err", {}, None)

    def test_ok_status_reachable(self):
        resp = mock.MagicMock(status=200)
        resp.__enter__.return_value = resp
        with mock.patch("urllib.request.urlopen", return_value=resp):
            self.assertTrue(dictionary._url_ok("http://x"))

    def test_404_is_broken(self):
        with mock.patch("urllib.request.urlopen",
                        self._urlopen_raising(self._http_error(404))):
            self.assertFalse(dictionary._url_ok("http://x"))

    def test_410_is_broken(self):
        with mock.patch("urllib.request.urlopen",
                        self._urlopen_raising(self._http_error(410))):
            self.assertFalse(dictionary._url_ok("http://x"))

    def test_429_is_reachable(self):
        with mock.patch("urllib.request.urlopen",
                        self._urlopen_raising(self._http_error(429))):
            self.assertTrue(dictionary._url_ok("http://x"))

    def test_503_is_reachable(self):
        with mock.patch("urllib.request.urlopen",
                        self._urlopen_raising(self._http_error(503))):
            self.assertTrue(dictionary._url_ok("http://x"))

    def test_403_bot_block_is_reachable(self):
        with mock.patch("urllib.request.urlopen",
                        self._urlopen_raising(self._http_error(403))):
            self.assertTrue(dictionary._url_ok("http://x"))

    def test_network_error_retried_then_reachable(self):
        calls = []

        def _open(req, timeout=None):
            calls.append(1)
            raise urllib.error.URLError("timeout")

        with mock.patch("urllib.request.urlopen", _open):
            self.assertTrue(dictionary._url_ok("http://x"))
        self.assertEqual(len(calls), 2)  # one retry before giving benefit of doubt


@mock.patch.object(catalog, "CATEGORIES", TWO_CATEGORIES)
class TestIndexAndLlms(unittest.TestCase):
    def skills(self):
        return [
            _skill("zeta", repo={"label": "z/r", "url": "https://github.com/z/r"}, source=None,
                   description="Ends with a period.", tags=["testing", "browser"]),
            _skill("alpha", category="🔍 Research"),
        ]

    def test_index_sorts_skills_counts_tags_and_adds_install(self):
        index = json.loads(catalog.render_index(self.skills()))
        self.assertEqual(index["categories"], sorted(TWO_CATEGORIES))
        self.assertEqual(index["tags"], {"browser": 1, "testing": 2})
        self.assertEqual([s["name"] for s in index["skills"]], ["alpha", "zeta"])
        self.assertEqual(index["skills"][0]["install"], "npx skills add a/r --skill alpha")
        self.assertIsNone(index["skills"][1]["install"])
        self.assertEqual(list(index["skills"][0]), [*catalog.FIELDS, "relations", "kits", "install", "skills_sh"])
        self.assertEqual(index["skills"][0]["relations"], [])

    def test_index_carries_declared_relations(self):
        index = json.loads(catalog.render_index([_skill(relations=[_relation()])]))
        self.assertEqual(index["skills"][0]["relations"], [_relation()])

    def test_index_links_the_lowercased_skills_sh_page_when_installable(self):
        skills = [_skill(url="https://github.com/Ab/Repo/tree/main/alpha"), _skill("bare", source=None)]
        index = json.loads(catalog.render_index(skills))
        self.assertEqual(index["skills"][0]["skills_sh"], "https://www.skills.sh/ab/repo/alpha")
        self.assertIsNone(index["skills"][1]["skills_sh"])

    def test_index_hides_the_skills_sh_link_of_a_skill_without_a_page(self):
        index = json.loads(catalog.render_index([_skill(skills_sh_page=False)]))
        self.assertIsNone(index["skills"][0]["skills_sh"])
        self.assertNotIn("skills_sh_page", index["skills"][0])

    def test_skills_sh_page_may_only_be_false(self):
        catalog.validate_skill(_skill(skills_sh_page=False))
        with self.assertRaisesRegex(ValueError, "skills_sh_page"):
            catalog.validate_skill(_skill(skills_sh_page=True))

    def test_llms_index_lists_every_tag_with_its_count(self):
        text = outputs.render_llms(self.skills())
        self.assertTrue(text.startswith("# The Great Skill Dictionary\n\n> "))
        self.assertIn("The catalog has 2 skills under 2 tags.", text)
        self.assertIn(f"`{outputs.RAW_BASE}/llms/tags/<tag>.txt`", text)
        self.assertTrue(text.endswith("## Tags\n\n- browser: 1\n- testing: 2\n"))
        self.assertNotIn("- [zeta]", text)

    def test_tag_files_hold_only_their_skills_and_link_skill_md_or_repo(self):
        files = outputs.llms_outputs(self.skills())
        self.assertEqual(sorted(files), ["llms.txt", "llms/tags/browser.txt", "llms/tags/testing.txt"])
        self.assertTrue(files["llms/tags/browser.txt"].startswith("# Skills tagged browser\n\n1 skill:\n"))
        self.assertNotIn("- [alpha](", files["llms/tags/browser.txt"])
        self.assertIn("- [alpha](https://raw.githubusercontent.com/a/r/main/SKILL.md): A. Category: 🔍 Research. "
                      "Tags: testing. Maturity: stable. Install: `npx skills add a/r --skill alpha`\n",
                      files["llms/tags/testing.txt"])
        self.assertIn("- [zeta](https://github.com/z/r): Ends with a period. Category: 🧪 Testing. "
                      "Tags: testing, browser. Maturity: stable.\n", files["llms/tags/testing.txt"])

    @mock.patch.object(outputs, "SPLIT_AT", 2)
    def test_a_tag_over_the_limit_splits_by_the_other_tags(self):
        skills = [_skill("a", tags=["py", "lint"]), _skill("b", tags=["py", "test"]),
                  _skill("c", tags=["py", "test", "lint"]), _skill("d", tags=["py"])]
        files = outputs.llms_outputs(skills)
        index = files["llms/tags/py.txt"]
        self.assertIn("4 skills, too many for one file.", index)
        self.assertIn(f"`{outputs.RAW_BASE}/llms/tags/py/<tag>.txt`", index)
        self.assertIn("- lint: 2\n- test: 2\n", index)
        self.assertIn("## Skills with no other tag\n\n- [d](", index)
        self.assertNotIn("- [a](", index)
        self.assertTrue(files["llms/tags/py/test.txt"].startswith("# Skills tagged py and test\n\n2 skills:\n"))
        self.assertIn("- [b](", files["llms/tags/py/test.txt"])
        self.assertNotIn("- [a](", files["llms/tags/py/test.txt"])
        self.assertIn("llms/tags/py/lint.txt", files)

    @mock.patch.object(outputs, "SPLIT_AT", 1)
    def test_splitting_recurses_until_each_file_fits(self):
        skills = [_skill("a", tags=["py", "test", "lint"]), _skill("b", tags=["py", "test", "lint"])]
        files = outputs.llms_outputs(skills)
        self.assertIn("- lint: 2\n", files["llms/tags/py/test.txt"])
        self.assertIn("- [a](", files["llms/tags/py/test/lint.txt"])
        self.assertIn("## Skills with no other tag", files["llms/tags/py/test/lint.txt"])


def _hit_names(hits):
    return [s["name"] for _, s in hits]


class TestFind(unittest.TestCase):
    def skills(self):
        return [
            _skill("pptx", description="Creates and edits PowerPoint presentations", tags=["slides"]),
            _skill("webapp-testing", description="Drives local web apps with Playwright", tags=["e2e-testing"],
                   agents=["CC"]),
            _skill("browser-beta", description="Tests web apps in a browser", tags=["e2e-testing"], maturity="beta"),
            _skill("browser-any", description="Tests web apps in a browser", tags=["e2e-testing"],
                   category="🔍 Research"),
            _skill("browser-cc", description="Tests web apps in a browser", tags=["e2e-testing"], agents=["CC"]),
            _skill("browser-cheap", description="Tests web apps in a browser", tags=["e2e-testing"],
                   cost={"invoke": 1, "always_on": 1, "measured": "2026-07"}),
        ]

    def test_text_match_ranks_and_drops_unrelated_skills(self):
        names = _hit_names(find.rank(self.skills(), "make slides"))
        self.assertEqual(names, ["pptx"])

    def test_word_endings_and_filler_words_are_ignored(self):
        self.assertEqual(find.tokens("Testing my apps"), ["test", "app"])
        self.assertIn("webapp-testing", _hit_names(find.rank(self.skills(), "tested")))

    def test_ties_go_to_maturity_then_portability_then_cost(self):
        names = _hit_names(find.rank(self.skills(), "browser"))
        self.assertEqual(names, ["browser-cheap", "browser-any", "browser-cc", "browser-beta"])

    def test_filters_combine(self):
        skills = self.skills()
        self.assertEqual(_hit_names(find.rank(skills, "", tags=["slides"])), ["pptx"])
        self.assertEqual(_hit_names(find.rank(skills, "browser", category="research")), ["browser-any"])
        cc = _hit_names(find.rank(skills, "", agent="CX"))
        self.assertNotIn("webapp-testing", cc)
        self.assertIn("browser-any", cc)

    def test_empty_query_lists_every_filtered_skill(self):
        self.assertEqual(len(find.rank(self.skills(), "")), len(self.skills()))
        self.assertEqual(len(find.rank(self.skills(), "I want to")), len(self.skills()))

    def test_limit_below_one_is_a_usage_error(self):
        for limit in ("0", "-1"):
            with self.subTest(limit), mock.patch("sys.stderr"), self.assertRaises(SystemExit) as raised:
                find.parse_args(["x", "--limit", limit])
            self.assertEqual(raised.exception.code, 2)

    def test_hit_links_skills_sh_only_when_installable(self):
        index = json.loads(catalog.render_index([_skill(), _skill("bare", source=None)]))["skills"]
        self.assertIn("   installs and security audits: https://www.skills.sh/a/r/alpha", find.format_hit(1, index[0]))
        self.assertNotIn("skills.sh", find.format_hit(1, index[1]))

    def test_main_exit_codes_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "index.json")
            with open(path, "w") as f:
                f.write(catalog.render_index(self.skills()))
            with mock.patch("sys.stdout") as out:
                self.assertEqual(find.main(["slides", "--json", "--index", path]), 0)
            printed = json.loads("".join(c.args[0] for c in out.write.call_args_list))
            self.assertEqual([s["name"] for s in printed], ["pptx"])
            self.assertEqual(printed[0]["install"], "npx skills add a/r --skill pptx")
            with mock.patch("sys.stderr") as err:
                self.assertEqual(find.main(["quantum", "--index", path]), 1)
            self.assertIn("npx skills find quantum", "".join(c.args[0] for c in err.write.call_args_list))


class TestDuplicates(unittest.TestCase):
    PDF = "Extracts text and tables from PDF files, fills PDF forms, merges and splits PDF documents"

    def skills(self, **pdf_copy):
        return [
            _skill("pdf", description=self.PDF, tags=["pdf", "documents"]),
            _skill("pdf-tools", description=self.PDF, tags=["pdf", "documents"],
                   source="https://raw.githubusercontent.com/o/p/main/SKILL.md", **pdf_copy),
            _skill("helm", description="Writes and lints Helm charts for Kubernetes", tags=["kubernetes"],
                   source="https://raw.githubusercontent.com/h/c/main/SKILL.md"),
            _skill("slides", description="Creates PowerPoint presentations", tags=["slides"],
                   source="https://raw.githubusercontent.com/s/p/main/SKILL.md"),
        ]

    def test_undeclared_lookalike_fails_with_the_line_to_add(self):
        found = duplicates.problems(self.skills())
        self.assertEqual(len(found), 1)
        self.assertIn("pdf and pdf-tools look alike", found[0])
        self.assertIn('{"skill": "pdf-tools", "kind": "alternative_to"', found[0])

    def test_relation_declared_on_either_side_clears_the_pair(self):
        self.assertEqual(duplicates.problems(self.skills(relations=[_relation("pdf")])), [])
        skills = self.skills()
        skills[0]["relations"] = [_relation("pdf-tools")]
        self.assertEqual(duplicates.problems(skills), [])

    def test_unrelated_skills_score_below_the_limit(self):
        self.assertEqual(duplicates.similar_pairs(self.skills()[2:]), [])

    def test_score_at_the_limit_counts(self):
        score = duplicates.similar_pairs(self.skills(), threshold=0)[0][0]
        self.assertEqual(len(duplicates.similar_pairs(self.skills(), threshold=score)), 1)

    def test_same_source_fails_even_when_declared(self):
        skills = self.skills(relations=[_relation("pdf")])
        skills[1]["source"] = skills[0]["source"]
        found = duplicates.problems(skills)
        self.assertEqual(len(found), 1)
        self.assertIn("pdf and pdf-tools have the same source", found[0])

    def test_skills_without_source_never_clash_on_it(self):
        skills = [_skill("a", source=None, tags=["x"]), _skill("b", source=None, description="B", tags=["y"])]
        self.assertEqual(duplicates.source_problems(skills), [])

    def test_bad_relation_targets(self):
        cases = {
            "not in the catalog": _relation("nope"),
            "relates to itself": _relation("pdf-tools"),
            "set the maturity in skills/pdf.json to archived": _relation("pdf", kind="replaces"),
        }
        for message, relation in cases.items():
            with self.subTest(message):
                found = duplicates.relation_problems(self.skills(relations=[relation]))
                self.assertEqual(len(found), 1)
                self.assertIn(message, found[0])

    def test_replacing_an_archived_skill_passes(self):
        skills = self.skills(relations=[_relation("pdf", kind="replaces")])
        skills[0]["maturity"] = "archived"
        self.assertEqual(duplicates.problems(skills), [])

    def test_catalog_has_no_undeclared_duplicates(self):
        self.assertEqual(duplicates.problems(catalog.load_skills()), [])


if __name__ == "__main__":
    unittest.main()


class TestRelations(unittest.TestCase):
    def skills(self):
        return [
            _skill("alpha", relations=[_relation("beta", "pairs_with"), _relation("gamma", "replaces")]),
            _skill("beta", category="🔍 Research", relations=[_relation("delta", "requires")]),
            _skill("gamma", maturity="archived", relations=[_relation("delta", "alternative_to")]),
            _skill("delta"),
        ]

    def test_links_show_each_relation_from_both_ends(self):
        found = relations.links(self.skills())
        self.assertEqual(found["alpha"], {"Goes well with": {"beta"}, "Replaces": {"gamma"}})
        self.assertEqual(found["beta"], {"Goes well with": {"alpha"}, "Requires": {"delta"}})
        self.assertEqual(found["gamma"], {"Replaced by": {"alpha"}, "Alternatives": {"delta"}})
        self.assertEqual(found["delta"], {"Required by": {"beta"}, "Alternatives": {"gamma"}})

    def test_links_text_uses_a_fixed_label_order(self):
        text = relations.links_text({"Requires": {"z"}, "Goes well with": {"b", "a"}})
        self.assertEqual(text, " Goes well with: a, b. Requires: z.")
        self.assertEqual(relations.links_text({}), "")

    def test_tag_file_lines_carry_relations(self):
        files = outputs.llms_outputs(self.skills())
        self.assertIn("Maturity: stable. Alternatives: gamma. Required by: beta. Install:",
                      files["llms/tags/testing.txt"])

    def test_anchors_match_the_readme_table_of_contents(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "README.md"), encoding="utf-8") as f:
            readme = f.read()
        for category in catalog.CATEGORIES:
            with self.subTest(category):
                self.assertIn(f"- [{category}]({relations.anchor(category)})\n", readme)

    @mock.patch.object(catalog, "CATEGORIES", TWO_CATEGORIES)
    def test_graph_draws_each_category_with_relations_in_both_categories(self):
        text = relations.render_graph(self.skills())
        self.assertTrue(text.startswith(
            "# Skill graph\n\n- [🔍 Research](#-research)\n- [🧪 Testing](#-testing)\n"))
        research = text.split("## 🔍 Research")[1].split("## ")[0]
        self.assertIn('alpha["alpha"] ---|pairs with| beta["beta"]', research)
        self.assertIn('beta["beta"] -->|requires| delta["delta"]', research)
        self.assertNotIn("gamma", research)
        testing = text.split("## 🧪 Testing")[1]
        self.assertIn('alpha["alpha"] -->|replaces| gamma["gamma"]', testing)
        self.assertIn('gamma["gamma"] -.-|alternative to| delta["delta"]', testing)

    def test_graph_node_ids_have_no_hyphens(self):
        text = relations.render_graph([_skill("a-b", relations=[_relation("c-d")]), _skill("c-d")])
        self.assertIn('a_b["a-b"] ---|pairs with| c_d["c-d"]', text)

    def test_graph_without_relations_says_so(self):
        self.assertIn("No skill declares a relation yet.", relations.render_graph([_skill()]))


class TestRelatedSuggestions(unittest.TestCase):
    def test_rarer_shared_tags_rank_first_and_related_skills_are_left_out(self):
        skills = [
            _skill("me", tags=["common", "rare"], relations=[_relation("linked")]),
            _skill("linked", tags=["rare"]),
            _skill("rare-match", tags=["rare"]),
            _skill("common-match", tags=["common"]),
            _skill("other-common", tags=["common"]),
            _skill("third-common", tags=["common"]),
            _skill("unrelated", tags=["elsewhere"]),
        ]
        self.assertEqual(related.suggestions(skills, "me"), [
            ("rare-match", ["rare"]), ("common-match", ["common"]), ("other-common", ["common"]),
            ("third-common", ["common"])])

    def test_a_relation_declared_by_the_other_skill_also_counts(self):
        skills = [_skill("me"), _skill("them", relations=[_relation("me")])]
        self.assertEqual(related.suggestions(skills, "me"), [])

    def test_limit(self):
        skills = [_skill("me")] + [_skill(f"s{i}") for i in range(4)]
        self.assertEqual(len(related.suggestions(skills, "me", limit=2)), 2)

    @mock.patch.object(catalog, "load_skills", lambda: [_skill("me")])
    def test_unknown_skill_exits_2(self):
        with mock.patch("sys.stderr"):
            self.assertEqual(related.main(["nope"]), 2)


def _kit(name="web", tags=("frontend",), reviewed="2026-12", **over):
    kit = {"name": name, "title": name.title(), "description": "For web work.", "tags": list(tags),
           "reviewed": reviewed}
    kit.update(over)
    return kit


def _cost(always_on, invoke=1000):
    return {"invoke": invoke, "always_on": always_on, "measured": "2026-07"}


class TestKitFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = os.path.join(self.tmp.name, "kits")
        self.tags_file = os.path.join(self.tmp.name, "tags.json")
        catalog.save_tags(["frontend", "python"], self.tags_file)
        os.makedirs(self.dir)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, kit, file_name=None):
        with open(os.path.join(self.dir, file_name or f"{kit['name']}.json"), "w") as f:
            json.dump(kit, f)

    def test_loads_kits_by_name_with_each_parent_before_its_children(self):
        for kit in (_kit("web"), _kit("web-py", tags=["python"], extends="web"), _kit("a-py", extends="web"),
                    _kit("docs")):
            self.write(kit)
        self.assertEqual([k["name"] for k in kits.load_kits(self.dir, self.tags_file)],
                         ["docs", "web", "a-py", "web-py"])

    def test_no_kits_dir_means_no_kits(self):
        self.assertEqual(kits.load_kits(os.path.join(self.tmp.name, "none"), self.tags_file), [])

    def test_invalid_kit_files_rejected(self):
        bad = {
            "name": _kit("Web"),
            "missing field": {k: v for k, v in _kit().items() if k != "reviewed"},
            "extra field": _kit(skills=["a"]),
            "empty title": _kit(title=" "),
            "unknown tag": _kit(tags=["backend"]),
            "no tags": _kit(tags=[]),
            "month": _kit(reviewed="December"),
            "extends type": _kit(extends=["web"]),
        }
        for label, kit in bad.items():
            with self.subTest(label), self.assertRaises(ValueError):
                kits.validate_kit(kit, ["frontend"])

    def test_file_name_must_match_kit_name(self):
        self.write(_kit("web"), "other.json")
        with self.assertRaises(ValueError):
            kits.load_kits(self.dir, self.tags_file)

    def test_skill_kits_field_shape(self):
        catalog.validate_skill(_skill(kits=["web"]))
        for value in ([], ["web", "web"], ["Web"], "web"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                catalog.validate_skill(_skill(kits=value))

    def test_kits_saved_after_relations(self):
        skills_dir = os.path.join(self.tmp.name, "skills")
        catalog.save_skill(_skill(relations=[_relation()], kits=["web"]), skills_dir)
        with open(os.path.join(skills_dir, "alpha.json")) as f:
            self.assertEqual(tuple(json.load(f)), (*catalog.FIELDS, "relations", "kits"))


class TestKitChecks(unittest.TestCase):
    def test_valid_kits_have_no_problems(self):
        ks = [_kit("web"), _kit("py", tags=["python"], extends="web")]
        skills = [_skill("a", kits=["web"]), _skill("b", kits=["py"])]
        self.assertEqual(kits.check_kits(ks, skills), [])

    def test_each_problem_is_reported(self):
        cases = {
            "names unknown kit nope": ([_kit()], [_skill(kits=["web", "nope"])]),
            "kit web has no skills": ([_kit()], [_skill()]),
            "holds a and b, which are alternatives": (
                [_kit()], [_skill("a", kits=["web"], relations=[_relation("b", "alternative_to")]),
                           _skill("b", kits=["web"])]),
            "adds 1001 always-on tokens": (
                [_kit()], [_skill("a", kits=["web"], cost=_cost(1000)), _skill("b", kits=["web"], cost=_cost(1))]),
            "holds archived skill old; new replaces it": (
                [_kit()], [_skill("old", kits=["web"], maturity="archived"),
                           _skill("new", relations=[_relation("old", "replaces")])]),
            "holds a, which requires b, not in the kit": (
                [_kit()], [_skill("a", kits=["web"], relations=[_relation("b", "requires")]), _skill("b")]),
            "extends itself": ([_kit(extends="web")], [_skill(kits=["web"])]),
            "extends unknown kit nope": ([_kit(extends="nope")], [_skill(kits=["web"])]),
            "chains are one level deep": (
                [_kit("a"), _kit("b", extends="a"), _kit("c", extends="b")],
                [_skill("x", kits=["a", "b", "c"])]),
        }
        for expected, (ks, skills) in cases.items():
            with self.subTest(expected):
                self.assertTrue(any(expected in p for p in kits.check_kits(ks, skills)), kits.check_kits(ks, skills))

    def test_archived_without_replacement_names_none(self):
        problems = kits.check_kits([_kit()], [_skill("old", kits=["web"], maturity="archived")])
        self.assertEqual(problems, ["kit web holds archived skill old"])

    def test_extending_kit_counts_its_parent(self):
        ks = [_kit("web"), _kit("py", tags=["python"], extends="web")]
        skills = [_skill("a", kits=["web"], cost=_cost(600)), _skill("b", kits=["py"], cost=_cost(500))]
        self.assertEqual([s["name"] for s in kits.members(ks[1], ks, skills)], ["a", "b"])
        self.assertEqual(kits.totals(ks[1], ks, skills), (1100, 2000))
        self.assertEqual(kits.check_kits(ks, skills), ["kit py adds 1100 always-on tokens, over the 1000 budget"])

    def test_alternatives_across_parent_and_child_are_caught(self):
        ks = [_kit("web"), _kit("py", tags=["python"], extends="web")]
        skills = [_skill("a", kits=["web"], relations=[_relation("b", "alternative_to")]), _skill("b", kits=["py"])]
        self.assertEqual(kits.check_kits(ks, skills), ["kit py holds a and b, which are alternatives"])


class TestFittingKits(unittest.TestCase):
    KITS = [_kit("web", tags=["frontend", "api"]), _kit("py", tags=["python"], extends="web"),
            _kit("docs", tags=["writing"])]

    def test_joins_every_kit_sharing_a_tag(self):
        skill = _skill("new", tags=["frontend", "writing"])
        self.assertEqual(kits.fitting_kits(skill, self.KITS, [skill]), (["web", "docs"], []))

    def test_no_shared_tag_joins_nothing(self):
        self.assertEqual(kits.fitting_kits(_skill("new", tags=["other"]), self.KITS, []), ([], []))

    def test_extending_kit_needs_a_parent_tag_too(self):
        self.assertEqual(kits.fitting_kits(_skill("new", tags=["python", "data"]), self.KITS, []), ([], []))

    def test_skill_fitting_a_child_joins_it_not_the_parent(self):
        joined, skipped = kits.fitting_kits(_skill("new", tags=["python", "api"]), self.KITS, [])
        self.assertEqual(joined, ["py"])
        self.assertEqual(skipped, [("web", "it fits py, which extends this kit")])

    def test_alternative_already_inside_is_skipped(self):
        inside = _skill("old", kits=["web"], tags=["frontend"])
        new = _skill("new", tags=["frontend"], relations=[_relation("old", "alternative_to")])
        self.assertEqual(kits.fitting_kits(new, self.KITS, [inside]),
                         ([], [("web", "old, an alternative to it, is already in the kit")]))

    def test_alternative_declared_by_the_member_is_skipped_too(self):
        inside = _skill("old", kits=["web"], tags=["frontend"], relations=[_relation("new", "alternative_to")])
        joined, _ = kits.fitting_kits(_skill("new", tags=["frontend"]), self.KITS, [inside])
        self.assertEqual(joined, [])

    def test_skill_requiring_one_outside_the_kit_is_skipped(self):
        new = _skill("new", tags=["frontend"], relations=[_relation("base", "requires")])
        self.assertEqual(kits.fitting_kits(new, self.KITS, [_skill("other", kits=["web"])]),
                         ([], [("web", "it requires base, which is not in the kit")]))
        inside = _skill("base", kits=["web"])
        self.assertEqual(kits.fitting_kits(new, self.KITS, [inside])[0], ["web"])

    def test_over_budget_is_skipped(self):
        inside = _skill("big", kits=["web"], cost=_cost(990))
        joined, skipped = kits.fitting_kits(_skill("new", tags=["frontend"], cost=_cost(20)), self.KITS, [inside])
        self.assertEqual(joined, [])
        self.assertEqual(skipped, [("web", "it would put web over the 1000-token always-on budget")])

    def test_joining_a_parent_counts_against_its_children(self):
        child = _skill("big", kits=["py"], cost=_cost(990))
        _, skipped = kits.fitting_kits(_skill("new", tags=["frontend"], cost=_cost(20)), self.KITS, [child])
        self.assertEqual(skipped, [("web", "it would put py over the 1000-token always-on budget")])

    def test_the_skill_itself_is_not_counted(self):
        me = _skill("new", tags=["frontend"], kits=["web"], cost=_cost(900))
        self.assertEqual(kits.fitting_kits(me, self.KITS, [me]), (["web"], []))

    def test_fit_text(self):
        self.assertEqual(kits.fit_text("new", [], []), "new shares no tag with any starter kit.\n")
        text = kits.fit_text("new", ["py"], [("web", "it fits py, which extends this kit")])
        self.assertIn("- Joins py.\n- Left out of web: it fits py, which extends this kit.\n", text)


class TestKitReview(unittest.TestCase):
    def test_nothing_due_prints_nothing(self):
        self.assertEqual(kits.review_text([_kit(reviewed="2026-07")], [_skill(kits=["web"])], {}, "2026-12"), "")

    def test_kit_reviewed_six_months_ago_is_due(self):
        text = kits.review_text([_kit(reviewed="2026-06")], [_skill(kits=["web"])], {}, "2026-12")
        self.assertIn("- [ ] **Web** (`kits/web.json`): last reviewed 2026-06.\n", text)

    def test_fitting_skills_added_after_the_review_are_listed(self):
        skills = [_skill("in", kits=["web"]), _skill("later", tags=["frontend"]), _skill("before", tags=["frontend"]),
                  _skill("same-month", tags=["frontend"]), _skill("off-topic")]
        added = {"later": "2027-01", "before": "2026-11", "same-month": "2026-12", "off-topic": "2027-01"}
        text = kits.review_text([_kit(reviewed="2026-12")], skills, added, "2027-02")
        self.assertIn("skills added since that share its tags: later.", text)

    def test_months_between_crosses_years(self):
        self.assertEqual(kits.months_between("2026-07", "2027-01"), 6)

    def test_added_months_reads_first_commit_per_file(self):
        log = "2027-01\n\nskills/b.json\n2026-05\n\nskills/a.json\nskills/b.json\n"
        with mock.patch.object(kits.subprocess, "run", return_value=mock.Mock(stdout=log)):
            self.assertEqual(kits.added_months(), {"a": "2026-05", "b": "2026-05"})


class TestKitOutputs(unittest.TestCase):
    KITS = [_kit("web", tags=["testing"]), _kit("py", tags=["testing"], extends="web", description="Python web.")]

    def skills(self):
        return [_skill("a", kits=["web"], cost=_cost(100, 2000)), _skill("b", kits=["py"], source=None),
                _skill("c")]

    def summaries(self):
        return [kits.summary(k, self.KITS, self.skills()) for k in self.KITS]

    def test_summary_lists_parent_skills_first_with_totals_and_installs(self):
        py = self.summaries()[1]
        self.assertEqual(py, {"name": "py", "title": "Py", "description": "Python web.", "tags": ["testing"],
                              "extends": "web", "reviewed": "2026-12", "skills": ["a", "b"], "always_on": 150,
                              "invoke": 3000, "install": ["npx skills add a/r --skill a"]})

    def test_index_lists_kits_and_each_skills_kits(self):
        index = json.loads(catalog.render_index(self.skills(), self.summaries()))
        self.assertEqual([k["name"] for k in index["kits"]], ["web", "py"])
        self.assertEqual([s["kits"] for s in index["skills"]], [["web"], ["py"], []])

    def test_llms_index_lists_kits_before_tags_only_when_there_are_some(self):
        text = outputs.render_llms(self.skills(), self.summaries())
        self.assertIn(f"## Starter kits\n\n", text)
        self.assertIn(f"- [Py]({outputs.RAW_BASE}/llms/kits/py.txt): Python web. 2 skills, ~150 tokens always on.\n",
                      text)
        self.assertLess(text.index("## Starter kits"), text.index("## Tags"))
        self.assertNotIn("Starter kits", outputs.render_llms(self.skills()))

    def test_kit_file_names_its_parent_and_every_install_command(self):
        files = outputs.llms_outputs(self.skills(), self.summaries())
        py = files["llms/kits/py.txt"]
        self.assertTrue(py.startswith("# Starter kit: Py\n\nPython web.\n\nIt builds on the [Web]("))
        self.assertIn("2 skills, ~150 tokens always on and ~3k if every skill is invoked:\n\n- [a](", py)
        self.assertLess(py.index("- [a]("), py.index("- [b]("))
        self.assertIn("```bash\nnpx skills add a/r --skill a\n```\n", py)
        self.assertIn("No install command for b: follow the repository linked above.", py)
        self.assertNotIn("builds on", files["llms/kits/web.txt"])

    def test_readme_section_is_replaced_with_one_row_per_kit(self):
        readme = "# X\n\n## Starter kits\n\nold text\n\n## Categories\n"
        out = outputs.render_kits_section(readme, self.summaries())
        self.assertIn("| [Web](llms/kits/web.txt) | For web work | a | ~2k / ~100 |\n", out)
        self.assertIn("| [Py](llms/kits/py.txt) | Python web | b, plus Web's | ~3k / ~150 |\n\n## Categories\n", out)
        self.assertNotIn("old text", out)
        self.assertEqual(outputs.render_kits_section(out, self.summaries()), out)

    def test_readme_without_the_section(self):
        self.assertEqual(outputs.render_kits_section("# X\n", []), "# X\n")
        with self.assertRaises(ValueError):
            outputs.render_kits_section("# X\n", self.summaries())

    def test_kit_problems_stop_generate(self):
        with mock.patch.object(kits, "load_kits", return_value=[_kit("web")]):
            with self.assertRaisesRegex(ValueError, "kit web has no skills"):
                outputs.kit_summaries([_skill()])


class TestSkillsShCheck(unittest.TestCase):
    def test_reports_a_shown_link_whose_page_is_missing(self):
        lines = skills_sh.report([_skill()], lambda url: False)
        self.assertEqual(lines, ["alpha: https://www.skills.sh/a/r/alpha is a missing page; "
                                 'set "skills_sh_page": false in skills/alpha.json'])

    def test_reports_a_hidden_link_whose_page_now_exists(self):
        lines = skills_sh.report([_skill(skills_sh_page=False)], lambda url: True)
        self.assertEqual(lines, ["alpha: https://www.skills.sh/a/r/alpha now exists; "
                                 'remove "skills_sh_page" from skills/alpha.json'])

    def test_says_nothing_when_pages_match_or_cannot_be_read(self):
        skills = [_skill(), _skill("beta", skills_sh_page=False), _skill("bare", source=None)]
        self.assertEqual(skills_sh.report(skills, lambda url: url.endswith("alpha") or None), [])

    def test_a_page_with_the_noindex_tag_is_missing(self):
        self.assertFalse(skills_sh.is_real_page('<meta name="robots" content="noindex, follow"/>'))
        self.assertTrue(skills_sh.is_real_page("<title>alpha</title>"))
