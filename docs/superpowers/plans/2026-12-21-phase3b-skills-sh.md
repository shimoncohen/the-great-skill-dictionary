# Phase 3b: skills.sh installs and audits in the monthly sweep

**Goal:** each catalog skill shows how widely it is installed and what skills.sh's security partners found, refreshed
monthly, and search prefers the more installed of two equal matches. Design:
[skill catalog design](../specs/2026-12-20-skill-catalog-design.md), phase 3.

**First questions**
- **Already exists:** skills.sh publishes install counts and partner audits (Gen Agent Trust Hub, Socket, Snyk,
  Runlayer, ZeroLeaks). Its documented API (<https://skills.sh/docs/api>) needs a Vercel OIDC login a GitHub Actions
  job cannot get, except the audit endpoint, which answers without one. Install counts come from `/api/search`, which
  needs no login but is undocumented. The owner chose to use it, with soft failure.
- **Better way:** a separate `scripts/skills_sh.py` step in the existing monthly workflow, so `dictionary.py` (past
  the size limit) does not grow and a skills.sh outage cannot stop the cost re-measure. The field is optional, so the
  submission flow and hand-written files need no change.
- **Missing:** `karpathy-guidelines` has an audit but `/api/search` does not list it, so it gets no data. A check that
  each catalog name matches its upstream frontmatter name could join this sweep later.

## Tasks

1. `catalog.py`: optional `skills_sh` field (`installs`, `audits` as `{partner: status}`, `checked`), validated when
   present, written only when set, and always present in `index.json` (`null` when unknown).
2. `scripts/skills_sh.py`: match each skill with a `SKILL.md` by its lowercased `owner/repo/name` id, read its
   audits (404 means not audited yet), never clear a stored value (a failed call, an unlisted skill or missing
   audits keep the last ones), space calls 1.1 s apart.
3. `find.py`: installs break ties after maturity; each result prints installs and audits.
4. `cost-remeasure.yml` runs the script after the re-measure.
5. Docs: `docs/search.md`, README, CONTRIBUTING, the bundled skill.

## Checks

- Unit tests and `generate --check` pass.
- A real run fills 38 of the 40 skills (the other two: no `SKILL.md`, and not listed by search), and a rate-limited
  run exits 0 and keeps the previous values.
