"""Refresh each skill's skills.sh install count and security audit results.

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

from catalog import _MONTH_RE, is_word, load_skills, save_skill, write_outputs

# Neither endpoint needs a login. /api/search is undocumented: the documented /api/v1 search needs a Vercel token.
SEARCH_URL = "https://skills.sh/api/search?{}"
AUDIT_URL = "https://skills.sh/api/v1/skills/audit/{}"
USER_AGENT = "skill-dictionary-sweep"
# /api/search sends no rate-limit headers and answered 429 after about 60 calls in a minute.
CALL_SPACING_SECONDS = 1.1
FETCH_ERRORS = (OSError, http.client.HTTPException, ValueError, KeyError, TypeError, AttributeError)


def fetch_json(url):
    time.sleep(CALL_SPACING_SECONDS)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def skill_id(skill):
    owner, repo = skill["repo"]["url"].split("/")[3:5]
    return f"{owner}/{repo}/{skill['name']}".lower()  # skills.sh lowercases ids


def installs(skill, fetch):
    """The skill's install count, or None when skills.sh does not list it."""
    wanted = skill_id(skill)
    query = urllib.parse.urlencode({"q": skill["name"], "owner": wanted.split("/")[0], "limit": 200})
    for hit in fetch(SEARCH_URL.format(query))["skills"]:
        if hit["id"].lower() == wanted:
            count = hit["installs"]
            if type(count) is not int or count < 0:
                raise ValueError(f"unexpected install count {count!r}")
            return count
    return None


def audits(skill, fetch):
    """Partner verdicts as {partner: status}; empty when skills.sh has none."""
    try:
        result = fetch(AUDIT_URL.format(skill_id(skill)))
    except urllib.error.HTTPError as e:
        if e.code == 404:  # skills.sh audits a skill only after its first install
            return {}
        raise
    # Agents read these strings in find.py output, so anything but a plain word is dropped.
    return dict(sorted((a["slug"], a["status"]) for a in result["audits"]
                       if is_word(a["slug"]) and is_word(a["status"])))


def refresh(skill, month, fetch=None):
    """Update skill["skills_sh"] in place and return True, or keep the old value and return False.

    Stored values are never cleared: a skill skills.sh stops listing, or audits it stops returning, keep their last
    values, and `checked` shows how old they are."""
    old, fetch = skill.get("skills_sh") or {}, fetch or fetch_json
    try:
        count = installs(skill, fetch)
        if count is None:
            return False
        found = audits(skill, fetch) or old.get("audits", {})
        skill["skills_sh"] = {"installs": count, "audits": found, "checked": month}
    except FETCH_ERRORS as e:
        print(f"skills.sh: kept previous values for {skill['name']}: {e}", file=sys.stderr)
        return False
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
