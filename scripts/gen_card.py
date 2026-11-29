"""Profile cards in one pixel/terminal style (Rose Pine), with live GitHub data.

Writes assets/card.svg (avatar + profile), assets/projects.svg and assets/stats.svg.
usage: GITHUB_TOKEN=... python3 scripts/gen_card.py assets
Needs Pillow and a token (GraphQL is used for commits, PRs and the contribution calendar).
"""
import io, json, os, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
from xml.sax.saxutils import escape as esc

from PIL import Image, ImageEnhance

USER = "jatinydu"
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
# PROFILE_TOKEN (personal token, can see private repos) is preferred; GITHUB_TOKEN is the fallback.
TOKENS = [t.strip() for t in (os.environ.get("PROFILE_TOKEN"), os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_TOKEN")) if t and t.strip()]
TOKEN = TOKENS[0] if TOKENS else None

MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono','Cascadia Code',Menlo,Consolas,'Liberation Mono',monospace"
BASE, SURF, OVER, HL = "#191724", "#1f1d2e", "#26233a", "#403d52"
LOVE, GOLD, ROSE, PINE, FOAM, IRIS, TEXT, MUTED, SUBTLE = (
    "#eb6f92", "#f6c177", "#ebbcba", "#31748f", "#9ccfd8", "#c4a7e7", "#e0def4", "#6e6a86", "#908caa")
GREEN = "#a6da95"
HEAT = {"NONE": OVER, "FIRST_QUARTILE": "#463a66", "SECOND_QUARTILE": "#6c5799",
        "THIRD_QUARTILE": "#9a80cc", "FOURTH_QUARTILE": IRIS}
LANG_COLORS = {"TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Python": "#3572a5", "CSS": "#663399",
               "HTML": "#e34c26", "C++": "#f34b7d", "Shell": "#89e051", "SCSS": "#c6538c", "EJS": "#a91e50"}

W = 1000
FS, CH, LH = 14, 8.43, 22  # font size, approx mono char width, line height
PAD = 28

# projects shown on the projects card: (repo or None, name, description, stack, status)
PROJECTS = [
    (None, "EarlyFound", "tracks career pages, alerts on new roles", "next.js · scraping · cron", "building"),
    ("sip", "sip", "loyalty platform for small businesses", "saas · rewards", "building"),
    ("fyndwork", "fyndwork", "short-term micro-internships, matched fast", "next.js", "shipped"),
    (None, "QuickBookUs", "appointment booking and scheduling", "next.js · node · mongodb", "shipped"),
    ("linkid", "linkid", "open source project, GSSoC '26 / NSoC '26", "open source", "contributing"),
    ("frontend-interview-preparation", "frontend-interview-prep", "JS, React and machine coding prep guide", "guide", "shipped"),
]
STATUS_COLOR = {"building": GOLD, "shipped": FOAM, "contributing": IRIS}


# ------------------------------------------------------------------ github api
def req(url, data=None):
    global TOKEN
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-card"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    r = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        if e.code == 401 and TOKEN and len(TOKENS) > 1 and TOKEN != TOKENS[-1]:
            print("warning: token rejected (401), falling back to the next token", file=sys.stderr)
            TOKEN = TOKENS[TOKENS.index(TOKEN) + 1]
            return req(url, data)
        raise


def get(path):
    return json.loads(req(f"https://api.github.com{path}")[1])


def graphql(query, variables):
    d = json.loads(req("https://api.github.com/graphql", json.dumps({"query": query, "variables": variables}).encode())[1])
    if "errors" in d:
        raise RuntimeError(d["errors"])
    return d["data"]


def fetch():
    user = get(f"/users/{USER}")
    repos, page = [], 1
    while True:
        batch = get(f"/users/{USER}/repos?per_page=100&page={page}&type=owner")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"]]
    by_name = {r["name"]: r for r in repos}

    langs = {}
    for r in own:
        for k, v in get(f"/repos/{r['full_name']}/languages").items():
            langs[k] = langs.get(k, 0) + v

    add = dele = 0
    for r in own:
        for _ in range(6):
            status, body = req(f"https://api.github.com/repos/{r['full_name']}/stats/contributors")
            if status == 202:
                time.sleep(3)
                continue
            if status == 200 and body:
                for a in json.loads(body):
                    if (a.get("author") or {}).get("login", "").lower() == USER.lower():
                        add += sum(w["a"] for w in a["weeks"])
                        dele += sum(w["d"] for w in a["weeks"])
            break

    q = """query($u:String!){user(login:$u){
             pullRequests{totalCount} issues{totalCount}
             contributionsCollection{contributionCalendar{totalContributions
               weeks{contributionDays{contributionCount contributionLevel date}}}}}}"""
    g = graphql(q, {"u": USER})["user"]
    yq = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){totalCommitContributions}}}"""
    commits = 0
    for y in range(int(user["created_at"][:4]), datetime.now(timezone.utc).year + 1):
        commits += graphql(yq, {"u": USER, "f": f"{y}-01-01T00:00:00Z", "t": f"{y}-12-31T23:59:59Z"})["user"]["contributionsCollection"]["totalCommitContributions"]

    cal = g["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    cur = best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    for d in reversed(days):
        if d["contributionCount"]:
            cur += 1
        elif d is days[-1]:
            continue  # today may be empty yet
        else:
            break

    return {
        "repos": user["public_repos"], "followers": user["followers"],
        "stars": sum(r["stargazers_count"] for r in own),
        "commits": commits, "prs": g["pullRequests"]["totalCount"], "issues": g["issues"]["totalCount"],
        "loc_add": add, "loc_del": dele, "langs": langs,
        "calendar": cal, "cur_streak": cur, "best_streak": best,
        "repo_meta": {n: (by_name[n]["stargazers_count"], by_name[n]["language"]) for n in by_name},
    }


# ------------------------------------------------------------------ drawing helpers
class Text:
    """Lays out neofetch-style rows inside a column."""

    def __init__(self, x, y, width):
        self.x, self.y, self.w = x, y, width
        self.cols = int(width / CH)
        self.out = []

    def t(self, spans):
        inner = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in spans)
        self.out.append(f'<text x="{self.x}" y="{self.y}" font-size="{FS}" xml:space="preserve" style="white-space:pre">{inner}</text>')

    def head(self, label, right=""):
        lw = len(label) * CH + 10
        rw = (len(right) * CH + 10) if right else 0
        self.out.append(f'<text x="{self.x}" y="{self.y}" font-size="{FS}" fill="{TEXT}">{esc(label)}</text>'
                        f'<line x1="{self.x + lw:.0f}" y1="{self.y - 5}" x2="{self.x + self.w - rw:.0f}" y2="{self.y - 5}" stroke="{HL}"/>')
        if right:
            self.out.append(f'<text x="{self.x + self.w}" y="{self.y}" font-size="{FS}" text-anchor="end" fill="{MUTED}">{esc(right)}</text>')
        self.y += LH

    def row(self, key, val, vc=FOAM, kc=GOLD, extra=None):
        k, v = f"• {key}:: ", f" {val}"
        tail = extra or []
        tail_len = sum(len(s) for s, _ in tail)
        dots = "." * max(3, self.cols - len(k) - len(v) - tail_len)
        self.t([(k, kc), (dots, HL), (v, vc)] + tail)
        self.y += LH

    def gap(self, n=10):
        self.y += n


def frame(h, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">
  <style>text {{ font-family: {MONO}; }}</style>
  <clipPath id="c"><rect width="{W}" height="{h}" rx="12"/></clipPath>
  <g clip-path="url(#c)">
    <rect width="{W}" height="{h}" fill="{BASE}"/>
{body}
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="12" fill="none" stroke="{HL}"/>
</svg>
'''


def pixel_avatar(x0, y0, size, cells):
    img = Image.open(io.BytesIO(req(f"https://github.com/{USER}.png?size=240")[1])).convert("RGB")
    img = ImageEnhance.Contrast(img).enhance(1.15).resize((cells, cells), Image.LANCZOS)
    step = size / cells
    return "".join(
        f'<rect x="{x0 + i * step:.1f}" y="{y0 + j * step:.1f}" width="{step - 1:.1f}" height="{step - 1:.1f}" fill="#{"%02x%02x%02x" % img.getpixel((i, j))}"/>'
        for j in range(cells) for i in range(cells))


def fmt(n):
    return f"{n:,}"


# ------------------------------------------------------------------ cards
def card():
    IS = 368
    t = Text(PAD + IS + 34, PAD + 40, W - (PAD + IS + 34) - PAD)
    t.head(f"{USER}@ubuntu")
    t.row("OS", "Ubuntu + Kali Linux")
    t.row("Role", "Full-Stack Developer")
    t.row("Location", "Raipur, India")
    t.row("Building", "EarlyFound")
    t.row("Focus", "Web, App, AI, SaaS, Cyber Security")
    t.gap(); t.head("- Stack")
    t.row("Languages", "TypeScript, JavaScript, Python")
    t.row("Frontend", "Next.js, React, Tailwind CSS")
    t.row("Backend", "Node.js, Express")
    t.row("Databases", "PostgreSQL, MongoDB, Redis")
    t.row("DevOps", "Docker, Kubernetes, Linux")
    t.row("Learning", "LangGraph, RAG, AI Agents", IRIS)
    h = PAD + IS + PAD
    body = (f'<rect x="{PAD - 4}" y="{PAD - 4}" width="{IS + 8}" height="{IS + 8}" fill="#0f0d17"/>'
            + pixel_avatar(PAD, PAD, IS, 46) + "".join(t.out))
    return frame(h, body)


def projects(s):
    t = Text(PAD, PAD + 14, W - 2 * PAD)
    t.head(f"{USER}@ubuntu:~/projects", "ls -l")
    for repo, name, desc, stack, status in PROJECTS:
        stars, lang = s["repo_meta"].get(repo, (0, None)) if repo else (0, None)
        lang = lang or "TypeScript"
        tag = f" [{status}]"
        t.row(name, desc, FOAM, extra=[(tag, STATUS_COLOR[status])])
        # meta line: pixel language square + stack + stars
        y = t.y - 4
        t.out.append(f'<rect x="{t.x + 16}" y="{y - 10}" width="9" height="9" fill="{LANG_COLORS.get(lang, SUBTLE)}"/>')
        meta = f"{lang.lower()} · {stack}"
        t.out.append(f'<text x="{t.x + 32}" y="{y}" font-size="12.5" fill="{MUTED}" xml:space="preserve" style="white-space:pre">{esc(meta)}'
                     + (f'<tspan fill="{GOLD}">  ★ {stars}</tspan>' if repo and stars else "")
                     + (f'<tspan fill="{HL}">   github.com/{USER}/{repo}</tspan>' if repo else "") + '</text>')
        t.y += LH - 4
        t.gap(6)
    h = int(t.y + 4)
    return frame(h, "".join(t.out))


def stats(s):
    cal = s["calendar"]
    t = Text(PAD, PAD + 14, W - 2 * PAD)
    t.head("- Contributions", f"{fmt(cal['totalContributions'])} in the last year")
    weeks = cal["weeks"]
    cell = (W - 2 * PAD) / len(weeks)
    gy = t.y - 6
    heat = []
    for i, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            wd = datetime.fromisoformat(d["date"]).isoweekday() % 7
            heat.append(f'<rect x="{PAD + i * cell:.1f}" y="{gy + wd * cell:.1f}" width="{cell - 2:.1f}" height="{cell - 2:.1f}" fill="{HEAT[d["contributionLevel"]]}"/>')
    t.out += heat
    t.y = gy + 7 * cell + 20
    legend_x = W - PAD - 5 * 14 - 40
    t.out.append(f'<text x="{legend_x - 8}" y="{t.y - 2}" font-size="11.5" text-anchor="end" fill="{MUTED}">less</text>'
                 + "".join(f'<rect x="{legend_x + k * 14}" y="{t.y - 12}" width="11" height="11" fill="{c}"/>' for k, c in enumerate(HEAT.values()))
                 + f'<text x="{legend_x + 5 * 14 + 4}" y="{t.y - 2}" font-size="11.5" fill="{MUTED}">more</text>')
    t.y += LH

    col_w = (W - 2 * PAD - 40) / 2
    left = Text(PAD, t.y, col_w)
    right = Text(PAD + col_w + 40, t.y, col_w)
    left.head("- GitHub Stats")
    left.row("Repos", fmt(s["repos"]))
    left.row("Stars", fmt(s["stars"]))
    left.row("Followers", fmt(s["followers"]))
    left.row("Commits", fmt(s["commits"]))
    left.row("Pull Requests", fmt(s["prs"]))
    left.row("Streak", f"{s['cur_streak']} days (best {s['best_streak']})")
    net = s["loc_add"] - s["loc_del"]
    left.row("Lines of Code", fmt(net))
    left.t([(f"  ( ", MUTED), (f"{fmt(s['loc_add'])}++", GREEN), (" , ", MUTED), (f"{fmt(s['loc_del'])}--", LOVE), (" )", MUTED)])
    left.y += LH

    right.head("- Languages")
    total = sum(s["langs"].values()) or 1
    top = sorted(s["langs"].items(), key=lambda kv: -kv[1])[:7]
    blocks = 20
    for name, b in top:
        pct = b / total * 100
        y = right.y
        right.out.append(f'<text x="{right.x}" y="{y}" font-size="{FS}" fill="{GOLD}">• {esc(name)}</text>')
        bx = right.x + 15 * CH
        on = max(1, round(blocks * pct / 100))
        col = LANG_COLORS.get(name, SUBTLE)
        for k in range(blocks):
            right.out.append(f'<rect x="{bx + k * 11:.1f}" y="{y - 11}" width="9" height="11" fill="{col if k < on else OVER}"/>')
        right.out.append(f'<text x="{right.x + right.w}" y="{y}" font-size="{FS}" text-anchor="end" fill="{FOAM}">{pct:.1f}%</text>')
        right.y += LH

    t.out += left.out + right.out
    h = int(max(left.y, right.y) + 18)
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    t.out.append(f'<text x="{W - PAD}" y="{h - 14}" font-size="10.5" text-anchor="end" fill="{MUTED}">updated {updated}</text>')
    return frame(h, "".join(t.out))


# ------------------------------------------------------------------ social buttons
def _bitmap(rows):
    return [[c == "#" for c in r] for r in rows]


def _holes(holes):
    g = [[True] * 9 for _ in range(9)]
    for x, y in holes:
        g[y][x] = False
    return g


ICONS = {
    "web": _bitmap(["..#####..", ".#..#..#.", "#..#.#..#", "#########", "#..#.#..#",
                    "#########", "#..#.#..#", ".#..#..#.", "..#####.."]),
    "x": _bitmap(["#.......#", ".#.....#.", "..#...#..", "...#.#...", "....#....",
                  "...#.#...", "..#...#..", ".#.....#.", "#.......#"]),
    "in": _holes([(1, 1), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7),
                  (3, 3), (3, 4), (3, 5), (3, 6), (3, 7), (4, 3), (5, 3), (6, 4), (6, 5), (6, 6), (6, 7)]),
    "mail": _bitmap(["#########", "##.....##", "#.#...#.#", "#..#.#..#", "#...#...#",
                     "#.......#", "#.......#", "#########", "........."]),
}

SOCIALS = [  # (file, icon, label, handle, color)
    ("web", "web", "portfolio", "jatinydu.vercel.app", IRIS),
    ("x", "x", "x.com", "@jatinydu", TEXT),
    ("linkedin", "in", "linkedin", "/in/jatinydu", FOAM),
    ("mail", "mail", "mail", "jatinkyadu@gmail.com", LOVE),
]


def social(icon, label, handle, color):
    w, h, px = 250, 56, 3.6
    cells = "".join(
        f'<rect x="{16 + i * px:.1f}" y="{12 + j * px:.1f}" width="{px - .6:.1f}" height="{px - .6:.1f}" fill="{color}"/>'
        for j, row in enumerate(ICONS[icon]) for i, on in enumerate(row) if on)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <style>text {{ font-family: {MONO}; }}</style>
  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BASE}" stroke="{HL}"/>
  {cells}
  <text x="66" y="24" font-size="11.5" fill="{MUTED}">{esc(label)}</text>
  <text x="66" y="41" font-size="13.5" fill="{color}">{esc(handle)}</text>
</svg>
'''


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    data = fetch()
    print(json.dumps({k: v for k, v in data.items() if k not in ("calendar", "repo_meta")}))
    for f, icon, label, handle, color in SOCIALS:
        with open(os.path.join(OUT, f"social-{f}.svg"), "w") as fh:
            fh.write(social(icon, label, handle, color))
    for name, svg in (("card.svg", card()), ("projects.svg", projects(data)), ("stats.svg", stats(data))):
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
