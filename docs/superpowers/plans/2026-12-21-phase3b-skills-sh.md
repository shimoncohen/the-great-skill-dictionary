# Phase 3b: link each skill to its skills.sh page

**Goal:** a reader or agent can see how widely a skill is installed and what security scanners found before
installing it. Design: [skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 3.

**First questions**
- **Already exists:** each skill's skills.sh page (`https://skills.sh/<owner>/<repo>/<name>`, lowercased) shows its
  live install count and its partner audits (Gen Agent Trust Hub, Socket, Snyk, Runlayer, ZeroLeaks), each linking to
  its report. The link is built from the catalog's own data, so no API call is needed.
- **Better way:** a monthly sweep that stored install counts and audit verdicts was built and dropped. Stored counts
  changed the top five of one in 78 test searches, so ranking gained almost nothing. The page shows the same numbers
  live. Raw verdicts change often and flag vendor skills (Snyk marks `pptx` "fail"), so they mislead without the
  report. The search API that has the counts is undocumented, and the documented one needs a Vercel login a GitHub
  Actions job cannot get.
- **Missing:** a skill skills.sh has never seen would link to a missing page. All 39 current links open; a new
  submission's link is not checked.

## Tasks

1. `catalog.py`: `skills_sh_url`, and `index.json` gains `skills_sh` (the page, or `null` without a `SKILL.md`).
2. `find.py` prints the link under each result.
3. Docs: `docs/search.md`, the bundled skill (check the audits before recommending), the design spec.
4. Tests for the link, its lowercasing, and its absence without a `SKILL.md`.

## Checks

- Unit tests and `generate --check` pass.
- Every generated link opens a skills.sh page.
