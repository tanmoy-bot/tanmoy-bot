"""Generates terminal-style animated SVGs for a GitHub profile README."""
import os, sys, json, html, datetime as dt, urllib.request, random

BG, PANEL, BORDER = "#0a0e14", "#0d1117", "#1f2937"
GREEN, CYAN, PURPLE, GREY, TEXT = "#22c55e", "#22d3ee", "#c084fc", "#6b7280", "#d1d5db"
LEVELS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"

CSS = f"""
text{{font-family:{FONT};font-size:14px;fill:{TEXT}}}
.g{{fill:{GREEN}}} .c{{fill:{CYAN}}} .p{{fill:{PURPLE}}} .d{{fill:{GREY}}} .b{{font-weight:700}}
.fade{{opacity:0;animation:fade .5s forwards}}
.type{{clip-path:inset(0 100% 0 0);animation:type var(--t,1s) steps(var(--n,20),end) forwards}}
.bar{{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow 1.2s ease-out forwards}}
.cur{{animation:blink 1s steps(1) infinite}}
.cell{{opacity:0;animation:fade .3s forwards}}
@keyframes fade{{to{{opacity:1}}}}
@keyframes type{{to{{clip-path:inset(0 0 0 0)}}}}
@keyframes grow{{to{{transform:scaleX(1)}}}}
@keyframes blink{{50%{{opacity:0}}}}
"""

def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"},
    )
    res = json.load(urllib.request.urlopen(req))
    if "errors" in res:
        raise SystemExit(res["errors"])
    return res["data"]["user"]

QUERY = """query($login:String!){user(login:$login){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false){nodes{languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 top: repositories(first:4,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:STARGAZERS_COUNT,direction:DESC}){nodes{name description stargazerCount primaryLanguage{name}}}
}}"""

def fetch(user):
    if "--demo" in sys.argv:
        start = dt.date.today() - dt.timedelta(days=371)
        weeks, d = [], start - dt.timedelta(days=(start.weekday() + 1) % 7)
        for _ in range(53):
            days = []
            for _ in range(7):
                days.append({"date": d.isoformat(), "contributionCount": max(0, random.randint(-6, 8)) if d <= dt.date.today() else 0})
                d += dt.timedelta(days=1)
            weeks.append({"contributionDays": days})
        langs = {"TypeScript": 350, "Elixir": 330, "Python": 160, "Go": 100}
        top = [{"name": "demo-repo", "description": "A demo", "stargazerCount": 3, "primaryLanguage": {"name": "Python"}}]
        return weeks, sum(x["contributionCount"] for w in weeks for x in w["contributionDays"]), langs, top
    u = gql(QUERY, {"login": user})
    cal = u["contributionsCollection"]["contributionCalendar"]
    langs = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return cal["weeks"], cal["totalContributions"], langs, u["top"]["nodes"]

def streaks(days):
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today may not have activity yet
        i -= 1
    cur = 0
    while i >= 0 and counts[i]:
        cur += 1
        i -= 1
    return cur, longest

def window(w, h, title, body, user):
    dots = "".join(f'<circle cx="{x}" cy="20" r="6" fill="{c}"/>' for x, c in [(22, "#ff5f57"), (42, "#febc2e"), (62, "#28c840")])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>{CSS}</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
<path d="M.5 40.5h{w-1}" stroke="{BORDER}"/>{dots}
<text x="{w/2}" y="25" text-anchor="middle" class="d" style="font-size:11px">{html.escape(user)}@github: {title}</text>
{body}</svg>'''

def prompt(user, cmd, y, delay=0.3):
    n = len(cmd)
    return (f'<text x="30" y="{y}"><tspan class="g">{user}@github</tspan><tspan>:~$ </tspan>'
            f'<tspan class="type" style="--n:{n};--t:{n*0.07:.2f}s;animation-delay:{delay}s">{html.escape(cmd)}</tspan></text>')

def stats_svg(user, total, cur, longest, best, langs):
    tot = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:3]
    rows = [(n, v / tot * 100) for n, v in top]
    rows.append(("Other", max(0, 100 - sum(p for _, p in rows))))
    s = prompt(user, "./stats.sh", 70)
    s += '<text x="30" y="98" class="fade" style="animation-delay:1.2s">Analyzing local contribution metrics...</text>'
    s += '<text x="30" y="135" class="c b fade" style="animation-delay:1.6s">🏆 Contribution Stats (Last Year)</text>'
    for i, (k, v) in enumerate([("Total Contributions", f"{total:,}"), ("Current Streak", f"{cur} days"), ("Longest Streak", f"{longest} days"), ("Most in a day", best)]):
        y = 165 + i * 25
        s += f'<text x="48" y="{y}" xml:space="preserve" class="fade" style="animation-delay:{1.9+i*.2}s">• {k.ljust(20)}: <tspan class="g b">{v}</tspan></text>'
    s += '<text x="470" y="135" class="c b fade" style="animation-delay:1.6s">🔥 Top Languages</text>'
    for i, (n, p) in enumerate(rows):
        y = 165 + i * 25
        d = 1.9 + i * .2
        col = PURPLE if i == 0 else TEXT
        s += (f'<text x="488" y="{y}" class="fade" style="animation-delay:{d}s;fill:{col}">• {html.escape(n)}</text>'
              f'<rect x="590" y="{y-11}" width="120" height="12" rx="2" fill="#1f2937"/>'
              f'<rect class="bar" x="590" y="{y-11}" width="{120*p/100:.1f}" height="12" rx="2" fill="{PURPLE if i==0 else "#9ca3af"}" style="animation-delay:{d}s"/>'
              f'<text x="722" y="{y}" class="d fade" style="animation-delay:{d}s">{p:.0f}%</text>')
    s += f'<text x="30" y="290" class="fade" style="animation-delay:3s"><tspan class="g">{user}@github</tspan>:~$</text>'
    s += f'<rect class="cur fade" x="{30 + (len(user) + 14) * 8.4:.0f}" y="277" width="9" height="17" fill="{TEXT}" style="animation-delay:3s"/>'
    return window(860, 320, "~/stats", s, user)

def contrib_svg(user, weeks, total, cur, longest, best_n, best_d, first, last):
    s = prompt(user, "./contributions --graph", 70)
    gx, gy, step = 70, 95, 15
    months = {}
    for wi, w in enumerate(weeks):
        for di, d in enumerate(w["contributionDays"]):
            dd = dt.date.fromisoformat(d["date"])
            if di == 0 and dd.day <= 7:
                months[wi] = dd.strftime("%b")
            c = d["contributionCount"]
            lvl = 0 if c == 0 else 1 if c < 3 else 2 if c < 6 else 3 if c < 10 else 4
            s += f'<rect class="cell" x="{gx+wi*step}" y="{gy+di*step}" width="11" height="11" rx="2" fill="{LEVELS[lvl]}" style="animation-delay:{1.0+wi*0.03:.2f}s"/>'
    for wi, m in months.items():
        s += f'<text x="{gx+wi*step}" y="88" class="d" style="font-size:10px">{m}</text>'
    W = 70 + len(weeks) * step + 30
    fy = gy + 7 * step + 25
    s += f'<path d="M20 {fy-15}h{W-40}" stroke="{BORDER}"/>'
    s += f'<text x="30" y="{fy+8}" class="fade" style="animation-delay:2.8s"><tspan class="g b">{total:,}</tspan> contributions in the last year</text>'
    s += f'<text x="30" y="{fy+32}" class="fade" style="animation-delay:2.9s">current streak <tspan class="c b">{cur} days</tspan> · longest <tspan class="c b">{longest} days</tspan></text>'
    s += f'<text x="{W-30}" y="{fy+8}" text-anchor="end" class="d fade" style="animation-delay:2.8s">{first} → {last}</text>'
    s += f'<text x="{W-30}" y="{fy+32}" text-anchor="end" class="d fade" style="animation-delay:2.9s">best day <tspan fill="#facc15" class="b">{best_n}</tspan> on {best_d}</text>'
    return window(W, fy + 50, "~/contributions --graph", s, user)

def projects_svg(user, repos):
    s = prompt(user, "./projects.sh", 70)
    if not repos:
        s += '<text x="30" y="110" class="d fade" style="animation-delay:1.2s">No public projects yet. Start building!</text>'
    for i, r in enumerate(repos[:4]):
        x, y = 30 + (i % 2) * 400, 95 + (i // 2) * 75
        d = 1.2 + i * .3
        desc = (r.get("description") or "No description")[:42]
        lang = (r.get("primaryLanguage") or {}).get("name", "")
        s += (f'<g class="fade" style="animation-delay:{d}s"><rect x="{x}" y="{y}" width="370" height="60" rx="8" fill="#111827" stroke="{BORDER}"/>'
              f'<text x="{x+16}" y="{y+26}" class="c b">{html.escape(r["name"])}</text>'
              f'<text x="{x+354}" y="{y+26}" text-anchor="end" class="d" style="font-size:12px">★ {r["stargazerCount"]} {html.escape(lang)}</text>'
              f'<text x="{x+16}" y="{y+46}" class="g" style="font-size:12px">✓ {html.escape(desc)}</text></g>')
    rows = max(1, (min(len(repos), 4) + 1) // 2)
    return window(860, 95 + rows * 75 + 20, "~/projects", s, user)

def main():
    user = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "you"
    weeks, total, langs, top = fetch(user)
    today = dt.date.today().isoformat()
    days = [d for w in weeks for d in w["contributionDays"] if d["date"] <= today]
    cur, longest = streaks(days)
    best = max(days, key=lambda d: d["contributionCount"])
    os.makedirs("assets", exist_ok=True)
    out = {
        "stats.svg": stats_svg(user, total, cur, longest, best["contributionCount"], langs),
        "contributions.svg": contrib_svg(user, weeks, total, cur, longest, best["contributionCount"], best["date"], days[0]["date"], days[-1]["date"]),
        "projects.svg": projects_svg(user, top),
    }
    for k, v in out.items():
        open(f"assets/{k}", "w", encoding="utf-8").write(v)
    print("wrote", ", ".join(out))

if __name__ == "__main__":
    main()
