"""Build the profile statistics card and the portfolio data from real GitHub data."""
import datetime as dt, json, os, sys, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
QUERY = """query($login:String!){user(login:$login){
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
  nodes{name pushedAt languages(first:10){edges{size node{name}}}}}
 contributionsCollection{contributionCalendar{totalContributions
  weeks{contributionDays{date contributionCount}}}}}}"""

def streaks(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    tail = counts[:-1] if counts and not counts[-1] else counts   # today may still be empty
    cur = 0
    for c in reversed(tail):
        if not c:
            break
        cur += 1
    return cur, best

def collect(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    cur, best = streaks([d["contributionCount"] for d in days])
    langs, repos = {}, []
    for r in user["repositories"]["nodes"]:
        repos.append({"name": r["name"], "pushed": (r["pushedAt"] or "")[:10]})
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    first = dt.date.fromisoformat(days[0]["date"]) if days else dt.date.today()
    return {"updated": dt.date.today().isoformat(), "contributions": cal["totalContributions"],
            "streak": cur, "best": best, "offset": (first.weekday() + 1) % 7,
            "days": [d["contributionCount"] for d in days], "repos": repos,
            "languages": sorted(langs.items(), key=lambda kv: -kv[1])}

def card(d):
    def t(x, y, s, size, fill="#E8EBF2", anchor="start"):
        return (f'<text x="{x}" y="{y}" font-family="ui-monospace,Consolas,Menlo,monospace" font-size="{size}" '
                f'fill="{fill}" text-anchor="{anchor}">{escape(str(s))}</text>')
    b = '<rect width="800" height="520" fill="#08090D"/>'
    for i, (v, label) in enumerate([(d["contributions"], "contributions"), (len(d["repos"]), "public repos"),
                                    (d["streak"], "day streak"), (d["best"], "best streak")]):
        x, y = 30 + (i % 2) * 400, 85 + (i // 2) * 125
        b += t(x, y, v, 76, "#00E5FF" if i == 0 else "#E8EBF2") + t(x, y + 34, label, 22, "#8B93A7")
    peak = max(d["days"] + [1])
    for n, c in enumerate(d["days"]):
        k = n + d["offset"]
        fill, op = ("#00E5FF", .3 + .7 * c / peak) if c else ("#171A23", 1)
        b += f'<rect x="{k//7*14 + 28}" y="{290 + k % 7 * 14}" width="11" height="11" fill="{fill}" opacity="{op:.2f}"/>'
    total = sum(s for _, s in d["languages"]) or 1
    x = 30
    for i, (name, size) in enumerate(d["languages"][:4]):
        color = ["#00E5FF", "#8B5CF6", "#E8EBF2", "#4B5268"][i]
        w = 740 * size / sum(s for _, s in d["languages"][:4])
        b += f'<rect x="{x:.1f}" y="420" width="{w:.1f}" height="10" fill="{color}"/>'
        b += f'<rect x="{30 + i*190}" y="458" width="12" height="12" fill="{color}"/>'
        b += t(50 + i * 190, 470, f"{name[:10]} {100*size/total:.0f}%", 19)
        x += w
    b += t(30, 505, f'updated {d["updated"]}', 16, "#8B93A7")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520" width="800" height="520">{b}</svg>\n'

def main():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": os.environ["GH_LOGIN"]}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if data.get("errors") or not data.get("data", {}).get("user"):
        sys.exit(f"GraphQL error: {data.get('errors')}")   # keeps the previous files
    d = collect(data["data"]["user"])
    (ROOT / "assets/generated/stats.svg").write_text(card(d), encoding="utf-8")
    (ROOT / "portfolio/assets/data.json").write_text(json.dumps(d) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
