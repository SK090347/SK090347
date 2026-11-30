"""Builds the live telemetry SVGs from the GitHub GraphQL API (run daily by Actions).
   python scripts/build_live.py <out_dir>      (needs GH_TOKEN / gh auth)
Outputs: overview-{dark,light}.svg and activity-{dark,light}.svg."""
import json, os, subprocess, sys, datetime as dt
from collections import Counter
from svgkit import Svg
from fontkit import THEMES, width

USER = os.environ.get("PROFILE_USER", "SK090347")
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"

Q = """query($login:String!){ user(login:$login){
  name createdAt followers{totalCount}
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
    totalCount nodes{ name stargazerCount isArchived
      languages(first:12, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } }
  contributionsCollection{ totalCommitContributions totalPullRequestContributions totalIssueContributions
    totalRepositoriesWithContributedCommits
    contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount weekday } } } } } }"""

def fetch():
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={Q}", "-F", f"login={USER}"],
                         check=True, capture_output=True, text=True).stdout
    return json.loads(out)["data"]["user"]

def streaks(days):
    counts = [d["contributionCount"] for d in days]
    longest = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0: i -= 1          # today is not over yet
    current = 0
    while i >= 0 and counts[i] > 0:
        current += 1; i -= 1
    return current, longest

def card_bg(s, W, H, T):
    s.raw(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{T["card"]}" stroke="{T["border"]}" stroke-width="1.5"/>')

def overview(t, u, days):
    T = THEMES[t]; W, H = 1200, 430
    repos = u["repositories"]["nodes"]
    cc = u["contributionsCollection"]; cal = cc["contributionCalendar"]
    cur, longest = streaks(days)
    tiles = [(f'{cal["totalContributions"]:,}', "Contributions", "past 12 months"),
             (f'{cc["totalCommitContributions"]:,}', "Commits", "past 12 months"),
             (f"{cur}", "Current Streak", "days"),
             (f"{longest}", "Longest Streak", "days")]
    s = Svg(W, H, "GitHub overview: " + "; ".join(f"{b}: {a} {c}" for a, b, c in tiles))
    s.css.append(".up{animation:up 1s ease-out}@keyframes up{from{transform:translateY(6px)}}")
    card_bg(s, W, H, T)
    tw = (W - 96) / 4
    for i, (num, lab, sub) in enumerate(tiles):
        x = 48 + i * tw
        if i: s.raw(f'<line x1="{x}" y1="48" x2="{x}" y2="168" stroke="{T["border"]}"/>')
        cx = x + tw / 2
        s.text(cx, 108, num, "PS6", 52, T["accent"] if i == 0 else T["text"], "middle", cls="up")
        s.text(cx, 142, lab, "IN6", 19, T["text"], "middle")
        s.text(cx, 166, sub, "IN4", 16, T["muted"], "middle")
    s.raw(f'<line x1="48" y1="204" x2="{W-48}" y2="204" stroke="{T["border"]}"/>')
    sizes, colors = Counter(), {}
    for r in repos:
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] += e["size"]; colors[e["node"]["name"]] = e["node"]["color"] or T["muted"]
    total = sum(sizes.values()) or 1
    top = sizes.most_common(6)
    s.text(48, 252, "Top Languages", "PS6", 22, T["text"])
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")
    s.text(W - 48, 252, f'{u["repositories"]["totalCount"]} public repositories · updated {stamp}', "IN4", 16, T["muted"], "end")
    bx, bw = 48, W - 96
    s.defs.append(f'<clipPath id="sb"><rect x="{bx}" y="274" width="{bw}" height="12" rx="6"/></clipPath>')
    s.raw(f'<rect x="{bx}" y="274" width="{bw}" height="12" rx="6" fill="{T["track"]}"/>')
    shown = sum(v for _, v in top) or 1
    s.raw('<g clip-path="url(#sb)">')
    x = bx
    for name, v in top:
        w = bw * v / shown
        s.raw(f'<rect x="{x:.1f}" y="274" width="{w+.6:.1f}" height="12" fill="{colors[name]}"/>'); x += w + 0
    s.raw('</g>')
    if not top:
        s.text(48, 330, "Language data appears as new public repositories are published.", "IN4", 18, T["muted"])
    for i, (name, v) in enumerate(top):
        cx = 48 + (i % 3) * (bw / 3); cy = 334 + (i // 3) * 44
        s.raw(f'<circle cx="{cx+7}" cy="{cy-6}" r="7" fill="{colors[name]}"/>')
        s.text(cx + 24, cy, name, "IN5", 19, T["text"])
        s.text(cx + 24 + width(name, "IN5", 19) + 10, cy, f"{100*v/total:.1f}%", "IN4", 18, T["muted"])
    with open(os.path.join(OUT, f"overview-{t}.svg"), "w") as f: f.write(s.render())

def activity(t, days, total):
    T = THEMES[t]
    cols, col = [], [None] * 7
    for d in days:
        col[d["weekday"]] = d
        if d["weekday"] == 6: cols.append(col); col = [None] * 7
    if any(col): cols.append(col)
    cols = cols[-53:]
    W = 1200; x0, y0 = 92, 118; step = (W - x0 - 48) / len(cols); cell = step - 4
    H = int(y0 + 7 * step + 70)
    s = Svg(W, H, f"Contribution activity: {total} contributions in the last year")
    s.css.append(".today{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.4}}")
    card_bg(s, W, H, T)
    s.text(48, 62, "Contribution Activity", "PS6", 24, T["text"])
    s.text(W - 48, 62, f"{total:,} contributions in the last year", "IN4", 17, T["muted"], "end")
    mx = max([d["contributionCount"] for d in days] + [1])
    def lvl(c):
        if c == 0: return 0
        r = c / mx
        return 1 if r <= .25 else 2 if r <= .5 else 3 if r <= .75 else 4
    last_day = days[-1]["date"] if days else ""
    for ci, cl in enumerate(cols):
        for r, d in enumerate(cl):
            if not d: continue
            x = x0 + ci * step; y = y0 + r * step
            cls = ' class="today"' if d["date"] == last_day else ""
            s.raw(f'<rect{cls} x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3.5" fill="{T["heat"][lvl(d["contributionCount"])]}"/>')
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        s.text(48, y0 + r * step + cell - 3, lab, "IN4", 14, T["muted"])
    last, last_ci = None, -9
    for ci, cl in enumerate(cols):
        d = next((x for x in cl if x), None)
        if not d: continue
        m = d["date"][5:7]
        if m != last and ci - last_ci >= 3 and ci < len(cols) - 2 and cl[0]:
            s.text(x0 + ci * step, y0 - 14, dt.date(2000, int(m), 1).strftime("%b"), "IN4", 14, T["muted"])
            last, last_ci = m, ci
    ly = H - 30
    mw = width("More", "IN4", 14)
    sx = W - 48 - mw - 10 - 5 * (cell + 5)
    s.text(sx - 10, ly, "Less", "IN4", 14, T["muted"], "end")
    for i in range(5):
        s.raw(f'<rect x="{sx + i*(cell+5):.1f}" y="{ly-cell+3:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3.5" fill="{T["heat"][i]}"/>')
    s.text(W - 48, ly, "More", "IN4", 14, T["muted"], "end")
    with open(os.path.join(OUT, f"activity-{t}.svg"), "w") as f: f.write(s.render())

if __name__ == "__main__":
    u = fetch()
    days = [d for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    os.makedirs(OUT, exist_ok=True)
    for t in THEMES:
        overview(t, u, days)
        activity(t, days, u["contributionsCollection"]["contributionCalendar"]["totalContributions"])
    print("ok", OUT)
