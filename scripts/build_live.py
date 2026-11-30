"""Builds the live telemetry SVGs from the GitHub GraphQL API (run daily by Actions).
   python scripts/build_live.py <out_dir>      (needs GH_TOKEN / gh auth)
Outputs: model-card.svg (stats + language weights), neural-activity.svg (contribution grid)."""
import json, os, subprocess, sys, datetime as dt
from collections import Counter
from svgkit import Svg
from fontkit import PALETTE as P, width

USER = os.environ.get("PROFILE_USER", "SK090347")
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"
GRAD = [P["cyan"], P["violet"], P["pink"]]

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

def lerp(a, b, t):
    a = [int(a[i:i+2], 16) for i in (1, 3, 5)]; b = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))

def ramp(t):
    return lerp(P["cyan"], P["violet"], t * 2) if t < .5 else lerp(P["violet"], P["pink"], (t - .5) * 2)

def streaks(days):
    counts = [d["contributionCount"] for d in days]
    longest = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0: i -= 1          # today not over yet
    current = 0
    while i >= 0 and counts[i] > 0:
        current += 1; i -= 1
    return current, longest

def frame(s, W, H, title, sub):
    s.raw(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{P["bg1"]}" stroke="{P["border"]}"/>')
    s.text(28, 42, title, "UB5", 17, P["text"], extra='letter-spacing="1"')
    s.text(W - 28, 41, sub, "JB4", 11, P["dim"], "end")

def model_card(u, days):
    W, H = 1200, 330
    s = Svg(W, H, f"{USER} model card: GitHub stats and language weights")
    s.defs.append('<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="%s"/><stop offset=".5" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % tuple(GRAD))
    s.css.append(".pulse{animation:p 2s ease-in-out infinite}@keyframes p{50%{opacity:.3}}")
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    frame(s, W, H, "MODEL CARD", f"updated {today} UTC · auto-generated")
    s.raw(f'<circle class="pulse" cx="{28+width("MODEL CARD","UB5",17)+26}" cy="36" r="4" fill="{P["green"]}"/>')
    repos = [r for r in u["repositories"]["nodes"]]
    cc = u["contributionsCollection"]; cal = cc["contributionCalendar"]
    cur, longest = streaks(days)
    stars = sum(r["stargazerCount"] for r in repos)
    wd = Counter()
    for d in days: wd[d["weekday"]] += d["contributionCount"]
    busiest = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"][max(wd, key=wd.get)] if wd and max(wd.values()) else "—"
    rows = [
        ("model", f"{USER}/sumit-kumar-ta"),
        ("architecture", "AI/ML student × full-stack builder"),
        ("public repos", str(u["repositories"]["totalCount"])),
        ("contributions · 1y", f'{cal["totalContributions"]:,}'),
        ("commits · 1y", f'{cc["totalCommitContributions"]:,}'),
        ("streak", f"{cur} days now · best {longest}"),
        ("busiest day", busiest),
        ("stars · followers", f'{stars} · {u["followers"]["totalCount"]}'),
    ]
    y = 84
    for k, v in rows:
        s.text(28, y, k, "JB4", 13, P["muted"])
        s.text(210, y, v, "JB7", 13, P["text"])
        y += 29
    s.raw(f'<line x1="600" y1="66" x2="600" y2="{H-26}" stroke="{P["border"]}"/>')
    # language weights
    sizes, colors = Counter(), {}
    for r in repos:
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] += e["size"]; colors[e["node"]["name"]] = e["node"]["color"] or P["muted"]
    total = sum(sizes.values()) or 1
    top = sizes.most_common(7)
    s.text(628, 84, "language weights  (bytes across public repos)", "JB4", 13, P["muted"])
    # stacked bar
    x, bw = 628, 544
    s.defs.append(f'<clipPath id="sb"><rect x="628" y="100" width="{bw}" height="14" rx="7"/></clipPath>')
    s.raw('<g clip-path="url(#sb)">')
    shown = sum(v for _, v in top)
    for name, v in top:
        w = bw * v / shown
        s.raw(f'<rect x="{x:.1f}" y="100" width="{w+.5:.1f}" height="14" fill="{colors[name]}"/>'); x += w
    s.raw('</g>')
    if not top:
        s.raw(f'<rect x="628" y="100" width="{bw}" height="14" rx="7" fill="#151d38"/>')
        s.text(628, 150, "weights initialising… new public repos incoming", "JB4", 13, P["dim"])
    y = 148
    for i, (name, v) in enumerate(top):
        cx = 628 + (i % 2) * 280; cy = y + (i // 2) * 34
        pct = 100 * v / total
        s.raw(f'<circle cx="{cx+6}" cy="{cy-5}" r="6" fill="{colors[name]}"/>')
        s.text(cx + 22, cy, name, "JB7", 13, P["text"])
        s.text(cx + 250, cy, f"w = {pct:.1f}%", "JB4", 13, P["muted"], "end")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "model-card.svg"), "w").write(s.render())

def activity(days, total):
    # align by weekday properly
    cols = []
    col = [None] * 7
    for d in days:
        col[d["weekday"]] = d
        if d["weekday"] == 6:
            cols.append(col); col = [None] * 7
    if any(col): cols.append(col)
    W, cell, x0, y0 = 1200, 20, 58, 88
    H = y0 + cell * 7 + 62
    s = Svg(W, H, f"{USER} contribution activity rendered as a neural activation map")
    s.css.append(".n{animation:fire 4s ease-in-out infinite}@keyframes fire{0%,100%{opacity:1}50%{opacity:.35}}")
    s.defs.append('<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.2"/></filter>')
    frame(s, W, H, "NEURAL ACTIVITY", f"{total:,} activations in the last year")
    mx = max([d["contributionCount"] for d in days] + [1])
    cols = cols[-53:]
    step = (W - x0 - 30) / len(cols)
    for ci, col in enumerate(cols):
        for r, d in enumerate(col):
            if not d: continue
            cx = x0 + ci * step + step / 2; cy = y0 + r * cell
            c = d["contributionCount"]
            if c == 0:
                s.raw(f'<circle cx="{cx:.1f}" cy="{cy}" r="2" fill="#1C2747"/>'); continue
            t = min(1, (c / mx) ** .6)
            col_ = ramp(t); rad = 3.2 + 4.2 * t
            dl = (ci * .06) % 4
            s.raw(f'<g class="n" style="animation-delay:{dl:.2f}s"><circle cx="{cx:.1f}" cy="{cy}" r="{rad+2:.1f}" fill="{col_}" opacity=".45" filter="url(#glow)"/>'
                  f'<circle cx="{cx:.1f}" cy="{cy}" r="{rad:.1f}" fill="{col_}"/></g>')
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        s.text(26, y0 + r * cell + 4, lab, "JB4", 10, P["dim"])
    # month labels
    last, last_ci = None, -9
    for ci, col in enumerate(cols):
        d = next((x for x in col if x), None)
        if not d: continue
        m = d["date"][5:7]
        if m != last and ci - last_ci >= 3 and ci < len(cols) - 2 and col[0]:
            s.text(x0 + ci * step + 2, y0 - 16, dt.date(2000, int(m), 1).strftime("%b"), "JB4", 10, P["dim"])
            last, last_ci = m, ci
    ly = H - 24
    s.text(28, ly, "idle", "JB4", 11, P["dim"])
    for i, t in enumerate([0, .25, .5, .75, 1]):
        s.raw(f'<circle cx="{70+i*20}" cy="{ly-4}" r="{2 if t==0 else 3.2+4.2*t:.1f}" fill="{"#1C2747" if t==0 else ramp(t)}"/>')
    s.text(176, ly, "firing", "JB4", 11, P["dim"])
    s.text(W - 28, ly, "each neuron = one day of commits, PRs, issues & reviews", "JB4", 11, P["dim"], "end")
    open(os.path.join(OUT, "neural-activity.svg"), "w").write(s.render())

if __name__ == "__main__":
    u = fetch()
    days = [d for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    model_card(u, days)
    activity(days, u["contributionsCollection"]["contributionCalendar"]["totalContributions"])
    print("ok", OUT)
