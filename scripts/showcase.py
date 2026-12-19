"""Generates assets/showcase.svg (static project grid) and assets/activity.svg (live recent pushes)."""
import os, json, html, datetime as dt, urllib.request
import generate
from generate import window, prompt, BORDER

USER = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "tanmoy-bot"
TOKEN = os.environ.get("GITHUB_TOKEN")

PROJECTS = [
    ("EcoSterile Rover", "FLAGSHIP", "#22c55e", "AI-powered agricultural rover", "crop/weed detection · sensors · dashboard"),
    ("UNO Q Sensor Hub", "BUILDING", "#22d3ee", "TF Mini lidar · MQ-135 · MQ-2 · LCD", "web dashboard with realtime 3D map"),
    ("R4 WiFi Rover", "HARDWARE", "#fbbf24", "UNO R4 WiFi · 4 motors · L298N", "web control hosted on the board"),
    ("Wi-Pest", "RESEARCH", "#c084fc", "WiFi CSI + acoustic pest sensing", "rats & insects in grain stores, no cameras"),
    ("VoteBridge", "PROTOTYPE", "#f472b6", "remote voting pathway", "for elderly & mobility-limited voters"),
    ("Crop Recommender", "ML", "#a3e635", "Random Forest crop recommendation", "web-based analyzer"),
]

def showcase_svg(user):
    s = prompt(user, "./showcase.sh --all", 70)
    for i, (name, tag, col, l1, l2) in enumerate(PROJECTS):
        x, y = 30 + (i % 2) * 400, 95 + (i // 2) * 85
        d = 1.2 + i * .25
        s += (f'<g class="fade" style="animation-delay:{d}s"><rect x="{x}" y="{y}" width="370" height="72" rx="8" fill="#111827" stroke="{BORDER}"/>'
              f'<rect x="{x}" y="{y+10}" width="3" height="52" rx="1.5" fill="{col}"/>'
              f'<text x="{x+16}" y="{y+26}" class="c b">{html.escape(name)}</text>'
              f'<text x="{x+354}" y="{y+26}" text-anchor="end" style="font-size:10px;fill:{col}">● {tag}</text>'
              f'<text x="{x+16}" y="{y+46}" style="font-size:12px">{html.escape(l1)}</text>'
              f'<text x="{x+16}" y="{y+62}" class="d" style="font-size:12px">{html.escape(l2)}</text></g>')
    return window(860, 95 + 3 * 85 + 15, "~/showcase", s, user)

def ago(ts):
    t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    sec = (dt.datetime.now(dt.timezone.utc) - t).total_seconds()
    for n, u in ((86400, "d"), (3600, "h"), (60, "m")):
        if sec >= n:
            return f"{int(sec // n)}{u} ago"
    return "just now"

def recent_pushes(user, limit=5):
    h = {"User-Agent": "profile-readme-bot", "Accept": "application/vnd.github+json"}
    if TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    try:
        req = urllib.request.Request(f"https://api.github.com/users/{user}/events/public?per_page=100", headers=h)
        events = json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        print("activity fetch failed:", e)
        return []
    out = []
    for ev in events:
        if ev.get("type") != "PushEvent":
            continue
        commits = ev["payload"].get("commits") or []
        if not commits:
            continue
        msg = commits[-1]["message"].splitlines()[0]
        out.append((ev["repo"]["name"].split("/")[-1], msg, ev["created_at"]))
        if len(out) == limit:
            break
    return out

def activity_svg(user, rows):
    s = prompt(user, "git log --all --author=me -5", 70)
    if not rows:
        s += '<text x="30" y="110" class="d fade" style="animation-delay:1.2s">No recent public pushes.</text>'
    for i, (repo, msg, ts) in enumerate(rows):
        y = 105 + i * 26
        d = 1.2 + i * .25
        msg = msg if len(msg) <= 46 else msg[:45] + "…"
        s += (f'<g class="fade" style="animation-delay:{d}s"><circle cx="36" cy="{y-4}" r="4" fill="#22c55e"/>'
              f'<text x="52" y="{y}" class="c b" style="font-size:13px">{html.escape(repo[:22])}</text>'
              f'<text x="250" y="{y}" style="font-size:13px">{html.escape(msg)}</text>'
              f'<text x="830" y="{y}" text-anchor="end" class="d" style="font-size:12px">{ago(ts)}</text></g>')
    return window(860, 105 + max(len(rows), 1) * 26 + 25, "~/activity", s, user)

def main():
    os.makedirs("assets", exist_ok=True)
    open("assets/showcase.svg", "w", encoding="utf-8").write(showcase_svg(USER))
    open("assets/activity.svg", "w", encoding="utf-8").write(activity_svg(USER, recent_pushes(USER)))
    print("wrote showcase.svg, activity.svg")

if __name__ == "__main__":
    main()
