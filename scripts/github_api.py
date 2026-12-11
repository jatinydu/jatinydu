"""Small GitHub REST + GraphQL client and the live-data fetch used by the README.

Token order: PROFILE_TOKEN (personal token, can see private repos), then GITHUB_TOKEN, then GH_TOKEN.
A PROFILE_TOKEN that is set but rejected stops the run instead of falling back: the fallback
token cannot see private work, so it would publish lower, wrong numbers.
"""
import json, os, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

USER = "jatinydu"
TOKENS = [t.strip() for t in (os.environ.get("PROFILE_TOKEN"), os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_TOKEN")) if t and t.strip()]
TOKEN = TOKENS[0] if TOKENS else None


def req(url, data=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    r = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        if e.code == 401 and TOKEN and TOKEN == os.environ.get("PROFILE_TOKEN", "").strip():
            # ::error:: shows as an annotation on the Actions run.
            print("::error::PROFILE_TOKEN was rejected (401): it is expired or revoked. "
                  "Create a new token and update the PROFILE_TOKEN secret; the README was left unchanged.",
                  file=sys.stderr)
            sys.exit(1)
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

    langs = {}
    for r in own:
        for k, v in get(f"/repos/{r['full_name']}/languages").items():
            langs[k] = langs.get(k, 0) + v

    add = dele = 0
    for r in own:
        for _ in range(10):  # stats endpoint answers 202 while GitHub computes it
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
        else:
            print(f"::warning::line stats for {r['full_name']} were still being computed; lines of code are undercounted this run",
                  file=sys.stderr)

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
        "repos_by_name": {r["name"]: r for r in repos},
        "events": get(f"/users/{USER}/events/public?per_page=60"),
    }
