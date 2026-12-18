"""Runs generate.py using only PUBLIC data (no special token needed)."""
import os, re, json, urllib.request
import generate

USER = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER")
TOKEN = os.environ.get("GITHUB_TOKEN")

def get(url, api=False):
    h = {"User-Agent": "profile-readme-bot"}
    if api:
        h["Accept"] = "application/vnd.github+json"
        if TOKEN:
            h["Authorization"] = f"Bearer {TOKEN}"
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read().decode()

def calendar(user):
    page = get(f"https://github.com/users/{user}/contributions")
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*\sfor="([^"]+)"[^>]*>\s*([^<]*)<', page):
        n = re.match(r"(\d+) contribution", m.group(2).strip())
        tips[m.group(1)] = int(n.group(1)) if n else 0
    cols = {}
    for tag in re.findall(r"<td\b[^>]*>", page):
        d = re.search(r'data-date="([\d-]+)"', tag)
        i = re.search(r'id="(contribution-day-component-(\d+)-(\d+))"', tag)
        if not (d and i):
            continue
        row, col = int(i.group(2)), int(i.group(3))
        cols.setdefault(col, {})[row] = {"date": d.group(1), "contributionCount": tips.get(i.group(1), 0)}
    if not cols:
        raise SystemExit("Could not read the contribution calendar from GitHub")
    weeks = [{"contributionDays": [c[r] for r in sorted(c)]} for _, c in sorted(cols.items())]
    total = sum(x["contributionCount"] for w in weeks for x in w["contributionDays"])
    return weeks, total

def repos(user):
    data = json.loads(get(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner&sort=pushed", api=True))
    own = [r for r in data if not r["fork"]]
    langs = {}
    for r in own[:30]:
        try:
            for k, v in json.loads(get(f"https://api.github.com/repos/{user}/{r['name']}/languages", api=True)).items():
                langs[k] = langs.get(k, 0) + v
        except Exception as e:
            print("skip languages for", r["name"], e)
    top = sorted(own, key=lambda r: -r["stargazers_count"])[:4]
    top = [{"name": r["name"], "description": r["description"], "stargazerCount": r["stargazers_count"],
            "primaryLanguage": {"name": r["language"]} if r["language"] else None} for r in top]
    return langs, top

def fetch(user):
    weeks, total = calendar(USER)
    langs, top = repos(USER)
    return weeks, total, langs, top

generate.fetch = fetch
generate.main()
