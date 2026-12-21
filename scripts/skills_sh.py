"""Refresh each skill's skills.sh install count.

Usage: python3 scripts/skills_sh.py --date YYYY-MM
Exit codes: 0 once the catalog loads, even when calls fail (those skills keep their previous values); 2 bad arguments.
Endpoints and field meanings: docs/search.md.
"""
import argparse
import http.client
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from catalog import _MONTH_RE, load_skills, save_skill, skills_sh_id, write_outputs

# /api/search needs no login but is undocumented: the documented /api/v1 search needs a Vercel token.
SEARCH_URL = "https://skills.sh/api/search?{}"
USER_AGENT = "skill-dictionary-sweep"
# /api/search sends no rate-limit headers and answered 429 after about 60 calls in a minute.
CALL_SPACING_SECONDS = 1.1
RATE_LIMIT_WAIT_SECONDS = 60
FETCH_ERRORS = (OSError, http.client.HTTPException, ValueError, KeyError, TypeError, AttributeError)


def fetch_json(url, wait=time.sleep):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    for attempt in (1, 2):
        wait(CALL_SPACING_SECONDS)
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 2:
                raise
            wait(RATE_LIMIT_WAIT_SECONDS)


def installs(skill, fetch):
    """The skill's install count, or None when skills.sh does not list it."""
    wanted = skills_sh_id(skill)
    query = urllib.parse.urlencode({"q": skill["name"], "owner": wanted.split("/")[0], "limit": 200})
    for hit in fetch(SEARCH_URL.format(query))["skills"]:
        if hit["id"].lower() == wanted:
            count = hit["installs"]
            if type(count) is not int or count < 0:
                raise ValueError(f"unexpected install count {count!r}")
            return count
    return None


def refresh(skill, month, fetch=None):
    """Update skill["skills_sh"] in place and return True, or keep the old value and return False.

    Stored values are never cleared: a skill skills.sh stops listing keeps its last count, and `checked` shows how
    old it is."""
    try:
        count = installs(skill, fetch or fetch_json)
    except FETCH_ERRORS as e:
        print(f"skills.sh: kept previous values for {skill['name']}: {e}", file=sys.stderr)
        return False
    if count is None:
        return False
    skill["skills_sh"] = {"installs": count, "checked": month}
    return True


def parse_month(text):
    if not _MONTH_RE.match(text):
        raise argparse.ArgumentTypeError("must be YYYY-MM")
    return text


def main(argv):
    parser = argparse.ArgumentParser(prog="skills_sh.py", description=__doc__.splitlines()[0])
    parser.add_argument("--date", required=True, type=parse_month, help="month of this sweep, YYYY-MM")
    args = parser.parse_args(argv)
    skills = [s for s in load_skills() if s["source"] is not None]
    refreshed = sum(refresh(s, args.date) for s in skills)
    for skill in skills:
        save_skill(skill)
    write_outputs()
    print(f"skills.sh: refreshed {refreshed} of {len(skills)} skills; the rest keep their previous values")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
