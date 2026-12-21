# The Great Skill Dictionary

[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](CONTRIBUTING.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![Last commit](https://img.shields.io/github/last-commit/shimoncohen/the-great-skill-dictionary?style=flat-square)](https://github.com/shimoncohen/the-great-skill-dictionary/commits/main)

A curated dictionary of **agent skills** — portable instruction packages (folders with a `SKILL.md` file) that extend AI coding agents like Claude Code, Codex, Gemini CLI, and Copilot CLI with new capabilities, workflows, and domain knowledge. Skills follow the open [Agent Skills spec](https://agentskills.io/), which is what makes most of them portable across agents.

Unlike existing skill lists, every entry here records **token cost**, **trigger type**, **agent support**, **maturity**, and **license** — so you can judge what a skill costs you before installing it.

## ⚠️ Disclaimers

- **Token counts are approximations**, marked with `~`. Always-on cost = the skill's name + description injected into the agent's context every turn. On-invoke cost = the full `SKILL.md` loaded when the skill activates. Each category table notes when its counts were measured.
- **Audit before you install.** A skill is a set of instructions injected into your agent's context — a prompt-injection surface. Read a skill's `SKILL.md` before installing it, especially from unfamiliar sources.

## Agent legend

| Code | — | Agent |
| --- | --- | --- |
| `✅ any` | — | Plain portable markdown — works in any [spec-compatible](https://agentskills.io/) agent |
| `CC` | — | Claude Code |
| `CX` | — | OpenAI Codex |
| `GM` | — | Gemini CLI |
| `CP` | — | GitHub Copilot CLI |

Skills marked with codes are known to work on (or are restricted to) those agents; `✅ any` means the skill is plain instructions with no agent-specific dependencies.

## Reading the tables

- **Trigger** — how the skill activates: `manual` (you run a slash command), `auto` (the agent activates it when relevant), `always-on` (hook or system-level, active every turn).
- **Cost ~(invoke / always-on)** — approximate token counts: what loading the full skill costs when it activates / what its name + description cost in context every turn. See the [disclaimers](#%EF%B8%8F-disclaimers).
- **Maturity** — `stable` / `beta` / `experimental` / `archived`, judged from repo activity and docs.
- **Install** — the [skills CLI](https://github.com/vercel-labs/skills) command that installs the skill into the current project (add `-g` for every project). "see repo" means the skill has no `SKILL.md` to install: follow the instructions in the repository the Repo column links to.

## Finding skills

From a clone of this repo, search the catalog by keyword:

```bash
python3 scripts/find.py "test my web app in a browser"
python3 scripts/find.py "write a research report" --agent CC
python3 scripts/find.py --tag playwright
```

It ranks skills by how well their name, tags and description match the words you type; ties go to stable, portable and cheaper ones. An agent does better by reading the catalog itself and picking by meaning, as described below. [docs/search.md](docs/search.md) covers the filters and the JSON output.

For agents:

- [`index.json`](index.json) holds every skill with all its fields, the tags in use and the categories.
- [`llms.txt`](llms.txt) lists every tag, and `llms/tags/<tag>.txt` lists each tag's skills in one short line each. An agent picks the tags that fit a request by meaning and reads only those files, so the reading stays small however big the catalog gets.
- The bundled `find-in-dictionary` skill teaches an agent to read the catalog this way and fall back to `npx skills find`. Install it with `npx skills add shimoncohen/the-great-skill-dictionary --skill find-in-dictionary` (add `-g` for every project).

Each skill's line in the tag files also names related skills: ones that go well with it, alternatives to it, and ones it replaces or requires. [docs/graph.md](docs/graph.md) draws them as one graph per category, and [docs/relations.md](docs/relations.md) explains the kinds.

## Installing skills

The Install column's `npx skills add` command works for most agents. To install by hand instead, copy the skill folder (the one containing `SKILL.md`) into your agent's skill directory:

- **Claude Code:** copy the skill folder to `~/.claude/skills/<name>/` (personal) or `.claude/skills/<name>/` (project), or install a plugin that bundles it via `/plugin`.
- **OpenAI Codex:** copy to `~/.codex/skills/<name>/`.
- **Gemini CLI:** copy to `~/.gemini/skills/<name>/`.
- **Copilot CLI:** copy to `~/.copilot/skills/<name>/`.
- **Any spec-compatible agent:** see the [Agent Skills spec](https://agentskills.io/) for your agent's skill directory.

Directory conventions may change between agent versions — check your agent's docs, and each skill's repository for skill-specific install notes.

## Categories

- [🪙 Token Reduction](#-token-reduction)
- [🛠️ Engineering Workflow](#%EF%B8%8F-engineering-workflow)
- [🧪 Testing](#-testing)
- [🎨 Design & Frontend](#-design--frontend)
- [🌐 Web Development](#-web-development)
- [📱 Mobile](#-mobile)
- [📚 Documentation](#-documentation)
- [🔒 Security](#-security)
- [🔌 API & Integration](#-api--integration)
- [☁️ DevOps & Cloud](#%EF%B8%8F-devops--cloud)
- [📊 Data & Analytics](#-data--analytics)
- [🧠 Memory & Knowledge](#-memory--knowledge)
- [⚙️ Automation & Scheduling](#%EF%B8%8F-automation--scheduling)
- [🤖 Agents & Orchestration](#-agents--orchestration)
- [🧩 Meta](#-meta)
- [🔍 Research](#-research)
- [📄 Documents](#-documents)
- [💼 Business & Productivity](#-business--productivity)

Also see: [📦 Skill Collections, Registries & Plugins](#-skill-collections-registries--plugins) · [Contributing](#contributing)

## 🪙 Token Reduction

Skills that cut token usage — compressed communication styles, output trimming, and context-saving delegation patterns.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| caveman | Compressed replies, ~75% fewer output tokens, full technical accuracy kept | manual | ✅ any | ~970 / ~40 | stable | MIT | 2026-07-03 | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | `npx skills add JuliusBrussee/caveman --skill caveman` |

*Token counts approximate, measured as of 2026-11.*

## 🛠️ Engineering Workflow

Process discipline for day-to-day development: brainstorming, planning, TDD, debugging, and code review workflows.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| brainstorming | Turns ideas into validated designs through collaborative dialogue before any code | auto | ✅ any | ~3.5k / ~40 | stable | MIT | 2026-07-10 | [obra/superpowers](https://github.com/obra/superpowers) | `npx skills add obra/superpowers --skill brainstorming` |
| karpathy-guidelines | Behavioral guardrails against common LLM coding mistakes: overcomplication, non-surgical edits | auto | ✅ any | ~480 / ~40 | stable | — | 2026-04-20 | [andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills) | `npx skills add forrestchang/andrej-karpathy-skills --skill karpathy-guidelines` |
| ponytail-lite | Single AGENTS.md that stops agents over-engineering — think like a lazy senior dev. Lite, plugin-free fork of ponytail | always-on | ✅ any | ~540 / ~540 | stable | MIT | 2026-06-28 | [ilindaniel/ponytail-lite](https://github.com/ilindaniel/ponytail-lite) | see repo |
| systematic-debugging | Root-cause-first debugging discipline; forbids guess-and-check fixes | auto | ✅ any | ~1.9k / ~20 | stable | MIT | 2026-07-10 | [obra/superpowers](https://github.com/obra/superpowers) | `npx skills add obra/superpowers --skill systematic-debugging` |
| test-driven-development | Red-green-refactor loop enforcement for every feature and bugfix | auto | ✅ any | ~1.9k / ~20 | stable | MIT | 2026-07-10 | [obra/superpowers](https://github.com/obra/superpowers) | `npx skills add obra/superpowers --skill test-driven-development` |
| writing-plans | Produces bite-sized, zero-context implementation plans from specs | auto | ✅ any | ~2.1k / ~20 | stable | MIT | 2026-07-10 | [obra/superpowers](https://github.com/obra/superpowers) | `npx skills add obra/superpowers --skill writing-plans` |

*Token counts approximate, measured as of 2026-12.*

## 🧪 Testing

Test authoring, coverage analysis, and app-level verification.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| webapp-testing | Drives and tests local web apps with Playwright | auto | CC | ~650 / ~30 | stable | Apache-2.0 | 2026-04-20 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) | `npx skills add anthropics/skills --skill webapp-testing` |

*Token counts approximate, measured as of 2026-07.*

## 🎨 Design & Frontend

Visual design quality, UI component work, and frontend best practices.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frontend-design | Produces distinctive, production-grade frontend interfaces instead of generic AI styling | auto | ✅ any | ~2k / ~40 | stable | Apache-2.0 | 2026-09-03 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | `npx skills add anthropics/skills --skill frontend-design` |
| slack-gif-creator | Knowledge and utilities for creating animated GIFs optimized for Slack. Provides constraints, validation tools, and animation concepts. Use when users request animated GIFs for Slack like "make me a GIF of X doing Y for Slack | auto | CC | ~1.4k / ~50 | stable | — | 2026-04-20 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/slack-gif-creator) | `npx skills add anthropics/skills --skill slack-gif-creator` |
| vercel-react-best-practices | React and Next.js performance patterns from the Vercel team | auto | ✅ any | ~1.2k / ~60 | stable | MIT | 2026-04-14 | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/main/skills/react-best-practices) | `npx skills add vercel-labs/agent-skills --skill vercel-react-best-practices` |
| web-design-guidelines | Review UI code for Web Interface Guidelines compliance. Use when asked to "review my UI", "check accessibility", "audit design", "review UX", or "check my site against best practices" | auto | ✅ any | ~330 / ~40 | stable | — | 2026-11-09 | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines) | `npx skills add vercel-labs/agent-skills --skill web-design-guidelines` |

*Token counts approximate, measured as of 2026-12.*

## 🌐 Web Development

Building and shipping web applications end to end.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| web-artifacts-builder | Generates code for elaborate claude.ai artifacts using React and Tailwind | auto | CC | ~580 / ~50 | stable | Apache-2.0 | 2026-04-20 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/web-artifacts-builder) | `npx skills add anthropics/skills --skill web-artifacts-builder` |

*Token counts approximate, measured as of 2026-07.*

## 📱 Mobile

iOS and Android app development: native, cross-platform, and app-store workflows.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| android-cli | Installs and drives Google's `android` CLI: projects, emulators, APK installs, SDK, docs | auto | CC · CX | ~5.4k / ~110 | stable | Apache-2.0 | 2026-12-14 | [android/skills](https://github.com/android/skills/tree/main/devtools/android-cli) | `npx skills add android/skills --skill android-cli` |
| swiftui-pro | Reviews SwiftUI code for modern APIs, maintainability, and performance | auto | ✅ any | ~1.1k / ~30 | beta | MIT | 2026-10-26 | [twostraws/SwiftUI-Agent-Skill](https://github.com/twostraws/SwiftUI-Agent-Skill/tree/main/swiftui-pro) | `npx skills add twostraws/SwiftUI-Agent-Skill --skill swiftui-pro` |

*Token counts approximate, measured as of 2026-12.*

## 📚 Documentation

Writing, generating, and maintaining docs.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| doc-coauthoring | Structured doc co-writing workflow: context gathering, drafting, reader-testing | auto | ✅ any | ~3.2k / ~80 | stable | Apache-2.0 | 2025-12-04 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/doc-coauthoring) | `npx skills add anthropics/skills --skill doc-coauthoring` |

*Token counts approximate, measured as of 2026-07.*

## 🔒 Security

Auditing, vulnerability hunting, and secure-coding review.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| differential-review | Security-focused review of diffs: hunts vulnerabilities introduced by a change | auto | CC · CX | ~1.4k / ~100 | stable | CC-BY-SA-4.0 | 2026-09-16 | [trailofbits/skills](https://github.com/trailofbits/skills/tree/main/plugins/differential-review/skills/differential-review) | `npx skills add trailofbits/skills --skill differential-review` |
| semgrep | Authors and refines Semgrep static-analysis rules | auto | CC · CX | ~2.8k / ~140 | stable | CC-BY-SA-4.0 | 2026-10-23 | [trailofbits/skills](https://github.com/trailofbits/skills/tree/main/plugins/static-analysis/skills/semgrep) | `npx skills add trailofbits/skills --skill semgrep` |

*Token counts approximate, measured as of 2026-09.*

## 🔌 API & Integration

APIs, MCP servers, and service integration.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mcp-builder | Guides building MCP servers in Python or TypeScript | auto | ✅ any | ~1.8k / ~50 | stable | Apache-2.0 | 2026-10-28 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/mcp-builder) | `npx skills add anthropics/skills --skill mcp-builder` |

*Token counts approximate, measured as of 2026-11.*

## ☁️ DevOps & Cloud

CI/CD, containers, infrastructure as code, and cloud operations.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| docker-compose-patterns | Creates, changes, and debugs Docker Compose setups, with a compose validation script | auto | ✅ any | ~1.8k / ~70 | stable | Apache-2.0 | 2026-12-07 | [docker/skills](https://github.com/docker/skills/tree/main/skills/docker-compose-patterns) | `npx skills add docker/skills --skill docker-compose-patterns` |
| github-actions-templates | Production-ready GitHub Actions workflows for testing, building, and deploying | auto | ✅ any | ~950 / ~40 | stable | MIT | 2026-09-29 | [wshobson/agents](https://github.com/wshobson/agents/tree/main/plugins/cicd-automation/skills/github-actions-templates) | `npx skills add wshobson/agents --skill github-actions-templates` |
| terraform-style-guide | HashiCorp's official HCL style conventions for writing and reviewing Terraform | auto | ✅ any | ~1.2k / ~30 | stable | MPL-2.0 | 2026-08-10 | [hashicorp/agent-skills](https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/terraform-style-guide) | `npx skills add hashicorp/agent-skills --skill terraform-style-guide` |

*Token counts approximate, measured as of 2026-12.*

## 📊 Data & Analytics

SQL, notebooks, data analysis, and charts.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exploratory-data-analysis | Bounded local profiling of CSV, TSV, JSON, and other scientific data files | auto | ✅ any | ~2.3k / ~60 | stable | MIT | 2026-10-01 | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/exploratory-data-analysis) | `npx skills add K-Dense-AI/scientific-agent-skills --skill exploratory-data-analysis` |
| supabase-postgres-best-practices | Postgres schema, query, and index practices from Supabase, for any Postgres | auto | ✅ any | ~570 / ~160 | stable | MIT | 2026-07-30 | [supabase/agent-skills](https://github.com/supabase/agent-skills/tree/main/skills/supabase-postgres-best-practices) | `npx skills add supabase/agent-skills --skill supabase-postgres-best-practices` |

*Token counts approximate, measured as of 2026-12.*

## 🧠 Memory & Knowledge

Persistent memory, knowledge graphs, and recall across sessions.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| obsidian-markdown | Writes Obsidian-flavored Markdown: wikilinks, embeds, callouts, and properties | auto | ✅ any | ~1.3k / ~50 | stable | MIT | 2026-12-14 | [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills/tree/main/plugins/obsidian/skills/obsidian-markdown) | `npx skills add obsidianmd/obsidian-skills --skill obsidian-markdown` |

*Token counts approximate, measured as of 2026-12.*

## ⚙️ Automation & Scheduling

Recurring tasks, background workers, and scheduled agent runs.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| agent-browser | Browser automation CLI for agents: navigate, fill forms, click, screenshot, extract | auto | CC | ~610 / ~180 | stable | Apache-2.0 | 2026-11-13 | [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser/tree/main/skills/agent-browser) | `npx skills add vercel-labs/agent-browser --skill agent-browser` |
| playwright-cli | Automates browser interactions and web testing through the Playwright CLI | auto | CC · CP | ~2.8k / ~20 | stable | Apache-2.0 | 2026-12-10 | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli/tree/main/skills/playwright-cli) | `npx skills add microsoft/playwright-cli --skill playwright-cli` |

*Token counts approximate, measured as of 2026-12.*

## 🤖 Agents & Orchestration

Subagents, parallel work, handoffs between agents, and multi-agent workflows.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dispatching-parallel-agents | Splits two or more independent tasks across parallel agents | auto | CC · CX · GM · CP | ~1.1k / ~20 | stable | MIT | 2026-07-24 | [obra/superpowers](https://github.com/obra/superpowers/tree/main/skills/dispatching-parallel-agents) | `npx skills add obra/superpowers --skill dispatching-parallel-agents` |
| subagent-driven-development | Executes an implementation plan task by task through subagents, with review between tasks | auto | CC · CX · GM · CP | ~3.8k / ~20 | stable | MIT | 2026-12-12 | [obra/superpowers](https://github.com/obra/superpowers/tree/main/skills/subagent-driven-development) | `npx skills add obra/superpowers --skill subagent-driven-development` |

*Token counts approximate, measured as of 2026-12.*

## 🧩 Meta

Skills for making skills: skill/plugin/agent development and skill discovery.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| find-skills | Discovers and installs skills from the open ecosystem when you ask "how do I X" | auto | ✅ any | ~1.1k / ~70 | stable | MIT | 2026-07-10 | [vercel-labs/skills](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) | `npx skills add vercel-labs/skills --skill find-skills` |
| skill-creator | Guides creating, structuring, and packaging new skills | auto | ✅ any | ~6.8k / ~60 | stable | Apache-2.0 | 2026-04-20 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/skill-creator) | `npx skills add anthropics/skills --skill skill-creator` |
| writing-skills | Best practices for authoring and testing skills, TDD-style | auto | ✅ any | ~3.1k / ~20 | stable | MIT | 2026-07-10 | [obra/superpowers](https://github.com/obra/superpowers) | `npx skills add obra/superpowers --skill writing-skills` |

*Token counts approximate, measured as of 2026-11.*

## 🔍 Research

Multi-source research, fact-checking, and synthesis.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deep-research | Multi-source web research with cited reports, using the Firecrawl and Exa MCP servers | auto | CC · CX · CP | ~870 / ~50 | stable | MIT | 2026-09-18 | [affaan-m/ECC](https://github.com/affaan-m/ECC/tree/main/.agents/skills/deep-research) | `npx skills add affaan-m/ECC --skill deep-research` |
| literature-review | Systematic, scoping, and narrative literature reviews over PubMed, arXiv, and Semantic Scholar | auto | ✅ any | ~2k / ~70 | stable | MIT | 2026-10-01 | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/literature-review) | `npx skills add K-Dense-AI/scientific-agent-skills --skill literature-review` |

*Token counts approximate, measured as of 2026-12.*

## 📄 Documents

Creating and editing office documents: PDF, Word, PowerPoint, Excel.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| docx | Creates and edits Word documents with tracked changes | auto | CC | ~1.4k / ~160 | stable | Source-available† | 2026-11-16 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/docx) | `npx skills add anthropics/skills --skill docx` |
| pdf | Generates and manipulates PDFs: forms, merging, extraction | auto | CC | ~1.3k / ~90 | stable | Source-available† | 2026-11-14 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/pdf) | `npx skills add anthropics/skills --skill pdf` |
| pptx | Creates and edits PowerPoint presentations | auto | CC | ~5.6k / ~160 | stable | Source-available† | 2026-11-16 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/pptx) | `npx skills add anthropics/skills --skill pptx` |
| xlsx | Creates and edits Excel spreadsheets with formulas | auto | CC | ~1.9k / ~200 | stable | Source-available† | 2026-11-16 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/xlsx) | `npx skills add anthropics/skills --skill xlsx` |

*Token counts approximate, measured as of 2026-12.*

†**Source-available, not open source:** code is visible on GitHub but licensed for use within Claude products only — not free to port to other agents or redistribute. "On GitHub" ≠ "free to use anywhere"; check the license before reuse.

## 💼 Business & Productivity

Non-dev skills: marketing, product management, comms, and brand work.

| Skill | Description | Trigger | Agents | Cost ~(invoke / always-on) | Maturity | License | Last edit | Repo | Install |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| brand-guidelines | Applies Anthropic brand colors and typography to artifacts | auto | ✅ any | ~430 / ~50 | stable | Apache-2.0 | 2026-04-20 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/brand-guidelines) | `npx skills add anthropics/skills --skill brand-guidelines` |
| internal-comms | Drafts status reports, newsletters, and FAQs in a consistent internal voice | auto | ✅ any | ~270 / ~70 | stable | Apache-2.0 | 2026-04-20 | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/internal-comms) | `npx skills add anthropics/skills --skill internal-comms` |

*Token counts approximate, measured as of 2026-07.*

## 📦 Skill Collections, Registries & Plugins

For further discovery and research. Skills found here are candidates for their own row in a category above once curated — these are places to browse for more. Includes [plugin marketplaces](#plugin-marketplaces) that bundle skills for one-command install in Claude Code.

### Collections

| Repo | Description | Stars | License | Last edit | Link |
| --- | --- | --- | --- | --- | --- |
| addyosmani/agent-skills | Production-grade engineering skills for AI coding agents from Addy Osmani | ![Stars](https://img.shields.io/github/stars/addyosmani/agent-skills?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/addyosmani/agent-skills?style=flat-square&label=) | [GitHub](https://github.com/addyosmani/agent-skills) |
| alirezarezvani/claude-skills | Large community skill pack, explicitly multi-agent portable | ![Stars](https://img.shields.io/github/stars/alirezarezvani/claude-skills?style=flat-square&label=%E2%AD%90) | — | ![Last commit](https://img.shields.io/github/last-commit/alirezarezvani/claude-skills?style=flat-square&label=) | [GitHub](https://github.com/alirezarezvani/claude-skills) |
| anthropics/skills | Anthropic's official example skills and skill spec template | ![Stars](https://img.shields.io/github/stars/anthropics/skills?style=flat-square&label=%E2%AD%90) | Apache-2.0 / Source-available† | ![Last commit](https://img.shields.io/github/last-commit/anthropics/skills?style=flat-square&label=) | [GitHub](https://github.com/anthropics/skills) |
| cloudflare/skills | Official skills for building on Cloudflare | ![Stars](https://img.shields.io/github/stars/cloudflare/skills?style=flat-square&label=%E2%AD%90) | Apache-2.0 | ![Last commit](https://img.shields.io/github/last-commit/cloudflare/skills?style=flat-square&label=) | [GitHub](https://github.com/cloudflare/skills) |
| expo/skills | Official skills for Expo projects and Expo Application Services | ![Stars](https://img.shields.io/github/stars/expo/skills?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/expo/skills?style=flat-square&label=) | [GitHub](https://github.com/expo/skills) |
| getsentry/skills | Agent skills used by the Sentry team for development | ![Stars](https://img.shields.io/github/stars/getsentry/skills?style=flat-square&label=%E2%AD%90) | Apache-2.0 | ![Last commit](https://img.shields.io/github/last-commit/getsentry/skills?style=flat-square&label=) | [GitHub](https://github.com/getsentry/skills) |
| google/skills | Official agent skills for Google products and technologies | ![Stars](https://img.shields.io/github/stars/google/skills?style=flat-square&label=%E2%AD%90) | Apache-2.0 | ![Last commit](https://img.shields.io/github/last-commit/google/skills?style=flat-square&label=) | [GitHub](https://github.com/google/skills) |
| huggingface/skills | Official skills for the Hugging Face ecosystem covering models, datasets, and ML workflows | ![Stars](https://img.shields.io/github/stars/huggingface/skills?style=flat-square&label=%E2%AD%90) | Apache-2.0 | ![Last commit](https://img.shields.io/github/last-commit/huggingface/skills?style=flat-square&label=) | [GitHub](https://github.com/huggingface/skills) |
| muratcankoylan/agent-skills-for-context-engineering | Skills for context engineering, multi-agent architectures, and production agent systems | ![Stars](https://img.shields.io/github/stars/muratcankoylan/agent-skills-for-context-engineering?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/muratcankoylan/agent-skills-for-context-engineering?style=flat-square&label=) | [GitHub](https://github.com/muratcankoylan/agent-skills-for-context-engineering) |
| obra/superpowers | Software-engineering methodology pack: TDD, debugging, planning workflows | ![Stars](https://img.shields.io/github/stars/obra/superpowers?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/obra/superpowers?style=flat-square&label=) | [GitHub](https://github.com/obra/superpowers) |
| tech-leads-club/agent-skills | Validated and security-reviewed skill library for professional coding agents | ![Stars](https://img.shields.io/github/stars/tech-leads-club/agent-skills?style=flat-square&label=%E2%AD%90) | — | ![Last commit](https://img.shields.io/github/last-commit/tech-leads-club/agent-skills?style=flat-square&label=) | [GitHub](https://github.com/tech-leads-club/agent-skills) |
| trailofbits/skills | Security-audit skills from Trail of Bits | ![Stars](https://img.shields.io/github/stars/trailofbits/skills?style=flat-square&label=%E2%AD%90) | CC-BY-SA-4.0 | ![Last commit](https://img.shields.io/github/last-commit/trailofbits/skills?style=flat-square&label=) | [GitHub](https://github.com/trailofbits/skills) |
| vercel-labs/agent-skills | Vercel official collection of agent skills for React, Next.js, and web development | ![Stars](https://img.shields.io/github/stars/vercel-labs/agent-skills?style=flat-square&label=%E2%AD%90) | — | ![Last commit](https://img.shields.io/github/last-commit/vercel-labs/agent-skills?style=flat-square&label=) | [GitHub](https://github.com/vercel-labs/agent-skills) |
| vercel-labs/skills | Vercel's skill collection and registry CLI | ![Stars](https://img.shields.io/github/stars/vercel-labs/skills?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/vercel-labs/skills?style=flat-square&label=) | [GitHub](https://github.com/vercel-labs/skills) |

*†See the Source-available note in the [📄 Documents](#-documents) section.*

### Registries & lists

| Name | Type | Stars | Last edit | Link |
| --- | --- | --- | --- | --- |
| awesome-agent-skills (heilcheng) | awesome-list | ![Stars](https://img.shields.io/github/stars/heilcheng/awesome-agent-skills?style=flat-square&label=%E2%AD%90) | ![Last commit](https://img.shields.io/github/last-commit/heilcheng/awesome-agent-skills?style=flat-square&label=) | [GitHub](https://github.com/heilcheng/awesome-agent-skills) |
| awesome-agent-skills (VoltAgent) | awesome-list | ![Stars](https://img.shields.io/github/stars/VoltAgent/awesome-agent-skills?style=flat-square&label=%E2%AD%90) | ![Last commit](https://img.shields.io/github/last-commit/VoltAgent/awesome-agent-skills?style=flat-square&label=) | [GitHub](https://github.com/VoltAgent/awesome-agent-skills) |
| awesome-claude-skills (travisvn) | awesome-list | ![Stars](https://img.shields.io/github/stars/travisvn/awesome-claude-skills?style=flat-square&label=%E2%AD%90) | ![Last commit](https://img.shields.io/github/last-commit/travisvn/awesome-claude-skills?style=flat-square&label=) | [GitHub](https://github.com/travisvn/awesome-claude-skills) |
| SkillHub | marketplace | — | — | [skillhub.club](https://www.skillhub.club/) |
| skills.sh | registry | — | — | [skills.sh](https://www.skills.sh/) |
| SkillsMP | registry | — | — | [skillsmp.com](https://skillsmp.com/) |

### Plugin marketplaces

Repos that expose a **Claude Code plugin marketplace** (a `.claude-plugin/marketplace.json`) — one `/plugin marketplace add owner/repo` installs a bundle of skills, commands, agents, and hooks together. Plugins are Claude Code-specific; the skills inside them are often portable and may also appear as their own rows above.

| Repo | Description | Stars | License | Last edit | Link |
| --- | --- | --- | --- | --- | --- |
| ananddtyagi/claude-code-marketplace | Community-driven marketplace for Claude Code commands and plugins | ![Stars](https://img.shields.io/github/stars/ananddtyagi/claude-code-marketplace?style=flat-square&label=%E2%AD%90) | — | ![Last commit](https://img.shields.io/github/last-commit/ananddtyagi/claude-code-marketplace?style=flat-square&label=) | [GitHub](https://github.com/ananddtyagi/claude-code-marketplace) |
| DietrichGebert/ponytail | Skills that make agents code like a lazy senior dev — avoid over-engineering and write less | ![Stars](https://img.shields.io/github/stars/DietrichGebert/ponytail?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/DietrichGebert/ponytail?style=flat-square&label=) | [GitHub](https://github.com/DietrichGebert/ponytail) |
| mattpocock/skills | Matt Pocock's engineering skills for real engineers — TDD, code review, domain modeling, and more | ![Stars](https://img.shields.io/github/stars/mattpocock/skills?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/mattpocock/skills?style=flat-square&label=) | [GitHub](https://github.com/mattpocock/skills) |
| ruvnet/ruflo | Agent meta-harness marketplace — multi-agent swarms, adaptive memory, RAG, and coordination skills | ![Stars](https://img.shields.io/github/stars/ruvnet/ruflo?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/ruvnet/ruflo?style=flat-square&label=) | [GitHub](https://github.com/ruvnet/ruflo) |
| wshobson/agents | Multi-harness agentic plugin marketplace for Claude Code, Codex CLI, Cursor, OpenCode, GitHub Copilot, and Gemini CLI | ![Stars](https://img.shields.io/github/stars/wshobson/agents?style=flat-square&label=%E2%AD%90) | MIT | ![Last commit](https://img.shields.io/github/last-commit/wshobson/agents?style=flat-square&label=) | [GitHub](https://github.com/wshobson/agents) |

## Contributing

Want to add a skill? Preferred: open a [Skill submission issue](../../issues/new?template=skill-submission.yml) — automation infers the details and opens a PR for review. Adding a [collection](../../issues/new?template=collection-submission.yml) or [plugin marketplace](../../issues/new?template=plugin-submission.yml) works the same way. Manual PRs also welcome; see [CONTRIBUTING.md](CONTRIBUTING.md) for the skill file template and rules. CI fails on a skill that looks like one already listed until the PR says how the two relate ([docs/duplicates.md](docs/duplicates.md)).
