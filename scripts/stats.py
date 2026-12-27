"""Build assets/generated/stats.svg from real GitHub data. Runs inside GitHub Actions."""
import json, os, sys, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets" / "generated" / "stats.svg"
QUERY = """query($login:String!){user(login:$login){
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
  nodes{languages(first:10){edges{size node{name}}}}}
 contributionsCollection{contributionCalendar{totalContributions
  weeks{contributionDays{date contributionCount}}}}}}"""

def streaks(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    # today may still be empty, so it does not break the current streak
    tail = counts[:-1] if counts and not counts[-1] else counts
    cur = 0
    for c in reversed(tail):
        if not c:
            break
        cur += 1
    return cur, best

def render(user):
    repos = user["repositories"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    cur, best = streaks([d["contributionCount"] for d in days])
    langs = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values())
    b = '<rect width="900" height="470" rx="14" fill="#111318"/>'
    def t(x, y, s, size, fill="#E6E9EF", anchor="start"):
        return (f'<text x="{x}" y="{y}" font-family="Consolas,Menlo,monospace" font-size="{size}" '
                f'fill="{fill}" text-anchor="{anchor}">{escape(str(s))}</text>')
    cards = [(cal["totalContributions"], "contributions"), (repos["totalCount"], "public repos"),
             (cur, "day streak"), (best, "best streak")]
    for i, (v, label) in enumerate(cards):
        x = 120 + i * 220
        b += t(x, 68, v, 46, "#00E5FF", "middle") + t(x, 100, label, 19, "#8A93A6", "middle")
    b += t(30, 150, "activity · last 12 months", 18, "#8A93A6")
    peak = max([d["contributionCount"] for d in days] + [1])
    for wi, w in enumerate(cal["weeks"][-53:]):
        for di, d in enumerate(w["contributionDays"]):
            c = d["contributionCount"]
            fill, op = ("#00E5FF", 0.3 + 0.7 * c / peak) if c else ("#1C202A", 1)
            b += f'<rect x="{30 + wi*16}" y="{166 + di*16}" width="12" height="12" rx="2" fill="{fill}" opacity="{op:.2f}"/>'
    b += t(30, 320, "most-used languages", 18, "#8A93A6")
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    if not top:
        b += t(30, 355, "no code detected in public repositories yet", 20)
    for i, (name, size) in enumerate(top):
        y = 350 + i * 25
        b += t(30, y, name, 18) + f'<rect x="220" y="{y-13}" width="{560*size/total:.0f}" height="12" rx="6" fill="#8B5CF6"/>'
        b += t(870, y, f"{100*size/total:.0f}%", 18, anchor="end")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 470" width="900" height="470">{b}</svg>\n'

def main():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": os.environ["GH_LOGIN"]}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if data.get("errors") or not data.get("data", {}).get("user"):
        sys.exit(f"GraphQL error: {data.get('errors')}")   # keeps the previous SVG
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(data["data"]["user"]), encoding="utf-8")

if __name__ == "__main__":
    main()
