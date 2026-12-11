"""Write live GitHub data into README.md as text: markdown tables, mermaid charts, a text
contribution heatmap and a recent-activity log. Nothing here is an image, so GitHub's image cache never serves
stale numbers: the README changes the moment the workflow commits it.

Each block lives between <!-- NAME:START --> and <!-- NAME:END --> markers in README.md;
everything outside the markers is left alone.

usage: GITHUB_TOKEN=... python3 scripts/update_readme.py [README.md]
"""
import json, re, sys
from collections import OrderedDict
from datetime import date, datetime, timezone

from github_api import USER, fetch

README = sys.argv[1] if len(sys.argv) > 1 else "README.md"

# Rose Pine, same palette as the static card.
IRIS, FOAM, GOLD, LOVE, ROSE, PINE, SUBTLE, BASE = (
    "#c4a7e7", "#9ccfd8", "#f6c177", "#eb6f92", "#ebbcba", "#31748f", "#908caa", "#191724")

# projects shown in the projects table: (repo or None, name, description, stack, status)
PROJECTS = [
    (None, "EarlyFound", "Tracks career pages and alerts on new roles", "Next.js · scraping · cron", "building"),
    ("sip", "sip", "Loyalty platform for small businesses", "SaaS · rewards", "building"),
    ("fyndwork", "fyndwork", "Short-term micro-internships, matched fast", "Next.js", "shipped"),
    (None, "QuickBookUs", "Appointment booking and scheduling", "Next.js · Node · MongoDB", "shipped"),
    (None, "linkid", "Open source project, GSSoC '26 / NSoC '26", "open source", "contributing"),
    ("frontend-interview-preparation", "frontend-interview-prep", "JS, React and machine-coding prep guide", "guide", "shipped"),
]
STATUS = {"building": "`building`", "shipped": "`shipped`", "contributing": "`contributing`"}

HEAT_CHARS = {"NONE": "·", "FIRST_QUARTILE": "░", "SECOND_QUARTILE": "▒", "THIRD_QUARTILE": "▓", "FOURTH_QUARTILE": "█"}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fmt(n):
    return f"{n:,}"


def mermaid_init(variables):
    return "%%{init: " + json.dumps({"theme": "base", "themeVariables": variables}) + "}%%"


# ------------------------------------------------------------------ blocks
def projects_block(s):
    rows = ["| Project | What it does | Stack | Status | ★ | Last push |",
            "| :-- | :-- | :-- | :-- | --: | :-- |"]
    for repo, name, desc, stack, status in PROJECTS:
        r = s["repos_by_name"].get(repo) if repo else None
        if r:
            link = f"[**{name}**](https://github.com/{USER}/{repo})"
            stars = fmt(r["stargazers_count"])
            pushed = r["pushed_at"][:10]
            stack = f"{r['language']} · {stack}" if r["language"] else stack
        else:
            link, stars, pushed = f"**{name}**", "–", "–"
        rows.append(f"| {link} | {desc} | {stack} | {STATUS[status]} | {stars} | {pushed} |")
    return "\n".join(rows)


def stats_block(s):
    left = [("repos", fmt(s["repos"])), ("stars", fmt(s["stars"])), ("followers", fmt(s["followers"])),
            ("commits", fmt(s["commits"]))]
    right = [("pull requests", fmt(s["prs"])), ("issues", fmt(s["issues"])),
             ("streak", f"{s['cur_streak']}d (best {s['best_streak']}d)"),
             ("lines", f"+{fmt(s['loc_add'])} / -{fmt(s['loc_del'])}")]
    width = 30

    def cell(k, v):
        return f"{k} {'.' * max(2, width - len(k) - len(v) - 2)} {v}"

    lines = [f"$ gh stats --user {USER} --all-time", ""]
    lines += [f"  {cell(*a)}    {cell(*b)}" for a, b in zip(left, right)]
    lines += ["", f"$ gh contributions --last-year", ""] + heatmap_lines(s)
    return "```text\n" + "\n".join(lines) + "\n```"


def heatmap_lines(s):
    cal = s["calendar"]
    weeks = cal["weeks"]
    grid = [[" "] * len(weeks) for _ in range(7)]
    month_at = {}
    for i, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            dt = date.fromisoformat(d["date"])
            grid[dt.isoweekday() % 7][i] = HEAT_CHARS[d["contributionLevel"]]
            if dt.day <= 7 and dt.isoweekday() % 7 == 0:  # first Sunday of a month starts its label
                month_at[i] = MONTHS[dt.month - 1]

    label_row, cursor = [" "] * len(weeks), 0
    for i in sorted(month_at):
        if i >= cursor and i + 3 <= len(weeks):
            label_row[i:i + 3] = month_at[i]
            cursor = i + 4

    pad = "     "
    lines = [pad + "".join(label_row)]
    for wd, name in enumerate(["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]):
        lines.append(f"{name if wd % 2 else '   '}  " + "".join(grid[wd]))
    legend = "less · ░ ▒ ▓ █ more"
    total = f"{fmt(cal['totalContributions'])} contributions in the last year"
    lines += ["", pad + total + " " * max(2, len(weeks) - len(total) - len(legend)) + legend]
    return lines


def describe(e):
    """One public event as (verb, detail), or None for events not worth showing."""
    t, p = e["type"], e.get("payload") or {}
    if t == "PushEvent":
        n = p.get("size") or len(p.get("commits") or [])
        return "pushed", (f"{n} commit{'s' if n != 1 else ''}" if n else "")
    if t == "PullRequestEvent":
        pr = p.get("pull_request") or {}
        verb = "merged PR" if p.get("action") == "closed" and pr.get("merged") else f"{p.get('action', '')} PR"
        return verb, f"#{pr.get('number', '')} {pr.get('title', '')}".strip()
    if t == "IssuesEvent":
        issue = p.get("issue") or {}
        return f"{p.get('action', '')} issue", f"#{issue.get('number', '')} {issue.get('title', '')}".strip()
    if t == "CreateEvent" and p.get("ref_type") == "repository":
        return "created", "new repository"
    if t == "ReleaseEvent":
        return "released", (p.get("release") or {}).get("tag_name", "")
    if t == "ForkEvent":
        return "forked", ""
    if t == "WatchEvent":
        return "starred", ""
    return None


def log_block(s, limit=8):
    rows, seen = [], set()
    for e in s["events"]:
        d = describe(e)
        if not d:
            continue
        key = (d[0], e["repo"]["name"], e["created_at"][:10])
        if key in seen:  # several pushes to one repo on one day read as one line
            continue
        seen.add(key)
        rows.append((e["created_at"][:10], d[0], e["repo"]["name"], d[1]))
        if len(rows) == limit:
            break
    if not rows:
        return "```text\n$ git log --author=" + USER + "\n\n  no public activity lately\n```"
    verb_w = max(len(r[1]) for r in rows)
    repo_w = max(len(r[2]) for r in rows)
    lines = [f"$ git log --author={USER} --all-repos -{limit}", ""]
    for day, verb, repo, detail in rows:
        detail = (detail[:48] + "…") if len(detail) > 49 else detail
        lines.append(f"  {day}  {verb:<{verb_w}}  {repo:<{repo_w}}  {detail}".rstrip())
    return "```text\n" + "\n".join(lines) + "\n```"


def monthly_block(s):
    per_month = OrderedDict()
    for wk in s["calendar"]["weeks"]:
        for d in wk["contributionDays"]:
            key = d["date"][:7]
            per_month[key] = per_month.get(key, 0) + d["contributionCount"]
    items = list(per_month.items())[-12:]
    labels = ", ".join(f'"{MONTHS[int(k[5:]) - 1]} {k[2:4]}"' for k, _ in items)
    values = ", ".join(str(v) for _, v in items)
    top = max([v for _, v in items] + [1])
    axis = {"backgroundColor": "transparent", "titleColor": SUBTLE,
            "xAxisLabelColor": SUBTLE, "xAxisLineColor": SUBTLE, "xAxisTickColor": SUBTLE,
            "yAxisLabelColor": SUBTLE, "yAxisLineColor": SUBTLE, "yAxisTickColor": SUBTLE,
            "yAxisTitleColor": SUBTLE, "plotColorPalette": IRIS}
    return "\n".join([
        "```mermaid",
        mermaid_init({"background": "transparent", "xyChart": axis}),
        "xychart-beta",
        '    title "Contributions per month"',
        f"    x-axis [{labels}]",
        f'    y-axis "contributions" 0 --> {int(top * 1.15) + 1}',
        f"    bar [{values}]",
        "```",
    ])


def languages_block(s):
    total = sum(s["langs"].values()) or 1
    ranked = sorted(s["langs"].items(), key=lambda kv: -kv[1])
    top, rest = ranked[:6], sum(v for _, v in ranked[6:])
    if rest:
        top.append(("Other", rest))
    colors = [IRIS, FOAM, GOLD, LOVE, ROSE, PINE, SUBTLE]
    theme = {"background": "transparent", "pieStrokeColor": BASE, "pieOuterStrokeColor": SUBTLE,
             "pieTitleTextColor": SUBTLE, "pieLegendTextColor": SUBTLE, "pieSectionTextColor": BASE,
             "pieSectionTextSize": "13px", "pieOpacity": "1"}
    theme.update({f"pie{i + 1}": c for i, c in enumerate(colors)})
    lines = ["```mermaid", mermaid_init(theme), 'pie title Code by language (bytes, own repos)']
    lines += [f'    "{name} {v / total * 100:.1f}%" : {v / total * 100:.1f}' for name, v in top]
    lines.append("```")
    return "\n".join(lines)


def updated_block(_):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return f'<p align="right"><sub>Live data, rebuilt daily by GitHub Actions · last run {now}</sub></p>'


BLOCKS = {"PROJECTS": projects_block, "STATS": stats_block, "LOG": log_block,
          "MONTHLY": monthly_block, "LANGUAGES": languages_block, "UPDATED": updated_block}


def render(text, data):
    for name, fn in BLOCKS.items():
        pattern = re.compile(rf"(<!-- {name}:START -->).*?(<!-- {name}:END -->)", re.S)
        if not pattern.search(text):
            print(f"warning: no {name} markers in {README}", file=sys.stderr)
            continue
        text = pattern.sub(lambda m: m.group(1) + "\n" + fn(data) + "\n" + m.group(2), text)
    return text


if __name__ == "__main__":
    data = fetch()
    print(json.dumps({k: v for k, v in data.items() if k not in ("calendar", "repos_by_name", "events")}))
    with open(README) as f:
        old = f.read()
    new = render(old, data)
    if new != old:
        with open(README, "w") as f:
            f.write(new)
