"""Check each skill's skills.sh link against the page skills.sh serves.

Usage: python3 scripts/skills_sh.py   (from the repository root)
Exit code: always 0; mismatches print as GitHub warnings. How the link is used: docs/search.md.
"""
import concurrent.futures
import urllib.request

import catalog

# skills.sh answers 200 for a page it has no skill for; only this tag tells the two apart.
_MISSING_PAGE_MARK = 'name="robots" content="noindex'


def is_real_page(html):
    return _MISSING_PAGE_MARK not in html


def page_exists(url):
    """True or False, or None when the page could not be read (an outage says nothing about the skill)."""
    req = urllib.request.Request(url, headers={"User-Agent": "skill-dictionary-bot"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return is_real_page(resp.read().decode("utf-8", "replace"))
    except Exception:
        return None


def report(skills, exists):
    pages = [(s, catalog.skills_sh_page(s)) for s in skills if catalog.skills_sh_page(s)]
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        found = list(pool.map(exists, [url for _, url in pages]))
    lines = []
    for (skill, url), real in zip(pages, found):
        shown = catalog.skills_sh_url(skill) is not None
        if shown and real is False:
            lines.append(f'{skill["name"]}: {url} is a missing page; '
                         f'set "skills_sh_page": false in skills/{skill["name"]}.json')
        elif not shown and real:
            lines.append(f'{skill["name"]}: {url} now exists; remove "skills_sh_page" from skills/{skill["name"]}.json')
    return lines


def main():
    lines = report(catalog.load_skills(), page_exists)
    for line in lines:
        print(f"::warning::{line}")
    if not lines:
        print("every skills.sh link matches its page")


if __name__ == "__main__":
    main()
