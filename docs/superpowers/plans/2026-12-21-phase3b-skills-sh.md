# Phase 3b: skills.sh installs in the monthly sweep

**Goal:** each catalog skill shows how widely it is installed and links to skills.sh's security audits, and search
prefers the more installed of two equal matches. Design:
[skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 3.

**First questions**
- **Already exists:** skills.sh publishes install counts, and each skill's page lists its partner audits (Gen Agent
  Trust Hub, Socket, Snyk, Runlayer, ZeroLeaks) with links to the reports. Its documented API
  (<https://skills.sh/docs/api>) needs a Vercel OIDC login a GitHub Actions job cannot get. Install counts come from
  `/api/search`, which needs no login but is undocumented; the owner chose to use it, with soft failure.
- **Better way:** audits are linked, not copied. Raw verdicts change often and flag vendor skills (Snyk marks `pptx`
  and `docx` "fail"), so a bare verdict misleads without its report. Installs are stored because ranking needs them
  for every skill at once, which live calls cannot do within skills.sh's rate limit. The sweep is its own script and
  workflow step, so `dictionary.py` (past the size limit) does not grow and a skills.sh outage cannot stop the cost
  re-measure. The field is optional, so the submission flow needs no change.
- **Missing:** `/api/search` does not list `karpathy-guidelines`, so it gets no count or link. A check that each
  catalog name matches its upstream frontmatter name could join this sweep later.

## Tasks

1. `catalog.py`: optional `skills_sh` field (`installs`, `checked`), validated when present, written only when set;
   `index.json` always carries it, adding `url` (the skills.sh page), or `null` when unknown.
2. `scripts/skills_sh.py`: match each skill with a `SKILL.md` by its lowercased `owner/repo/name` id, never clear a
   stored count (a failed call or an unlisted skill keeps the last one), space calls 1.1 s apart, always exit 0.
3. `find.py`: installs break ties after maturity; each result prints the count and the audits page.
4. `cost-remeasure.yml` runs the script after the re-measure.
5. Docs: `docs/search.md`, README, CONTRIBUTING, the bundled skill.

## Checks

- Unit tests and `generate --check` pass.
- A real run fills 38 of the 40 skills (the other two: no `SKILL.md`, and not listed by search), a rate-limited run
  exits 0 and keeps the previous values, and every generated skills.sh link opens.
