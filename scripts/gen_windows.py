"""Terminal windows for projects and stack (Rose Pine). usage: python3 scripts/gen_windows.py assets"""
import os, sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1]
os.makedirs(os.path.join(OUT, "projects"), exist_ok=True)

MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono','Cascadia Code',Menlo,Consolas,'Liberation Mono',monospace"
BASE, SURF, OVER, HL = "#191724", "#1f1d2e", "#26233a", "#403d52"
LOVE, GOLD, ROSE, PINE, FOAM, IRIS, TEXT, MUTED, SUBTLE = (
    "#eb6f92", "#f6c177", "#ebbcba", "#31748f", "#9ccfd8", "#c4a7e7", "#e0def4", "#6e6a86", "#908caa")


def frame(w, h, title, body, css="", active=False):
    border = f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="none" stroke="{"url(#bd)" if active else HL}" stroke-width="{1.5 if active else 1}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <style>
    text {{ font-family: {MONO}; }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0 }} }}{css}
  </style>
  <defs><linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{IRIS}"/><stop offset="1" stop-color="{LOVE}"/></linearGradient>
  <clipPath id="w"><rect width="{w}" height="{h}" rx="12"/></clipPath></defs>
  <g clip-path="url(#w)">
    <rect width="{w}" height="{h}" fill="{BASE}"/>
    <rect width="{w}" height="28" fill="{SURF}"/>
    <text x="14" y="18.5" font-size="11.5" fill="{MUTED}">{esc(title)}</text>
    <circle cx="{w - 18}" cy="14" r="4.5" fill="{LOVE}"/><circle cx="{w - 34}" cy="14" r="4.5" fill="{GOLD}"/><circle cx="{w - 50}" cy="14" r="4.5" fill="{FOAM}"/>
{body}
  </g>
  {border}
</svg>
'''


def prompt(x, y, cmd, size=13):
    return f'<text x="{x}" y="{y}" font-size="{size}"><tspan fill="{FOAM}">~</tspan> <tspan fill="{IRIS}">❯</tspan> <tspan fill="{TEXT}">{esc(cmd)}</tspan></text>'


# ------------------------------------------------------------ pacman (stack)
def pacman():
    W, H = 1000, 372
    pkgs = [
        ("typescript", "5.6.3-1"), ("nodejs", "22.11.0-1"), ("react", "19.0.0-1"), ("nextjs", "15.0.3-1"),
        ("tailwindcss", "4.0.0-1"), ("express", "4.21.1-1"), ("postgresql", "17.2-1"), ("mongodb", "8.0.3-1"),
        ("redis", "7.4.1-1"), ("docker", "27.3.1-1"), ("kubectl", "1.31.3-1"), ("git", "2.47.1-1"),
        ("neovim", "0.10.2-2"), ("zsh", "5.9-5"), ("hyprland", "0.45.2-1"), ("python", "3.12.7-1"),
    ]
    rows = []
    for i, (n, v) in enumerate(pkgs):
        c, r = i % 4, i // 4
        x, y = 24 + c * 240, 92 + r * 24
        rows.append(f'<text x="{x}" y="{y}" font-size="13.5"><tspan fill="{TEXT}" font-weight="700">{n}</tspan> <tspan fill="{FOAM}">{v}</tspan></text>')
    y0 = 92 + 4 * 24 + 22
    train = [("langchain", 78), ("langgraph", 64), ("rag-pipeline", 70), ("ai-agents", 52)]
    lines = [prompt(24, y0, "yay -S langchain langgraph rag-pipeline ai-agents"),
             f'<text x="24" y="{y0 + 24}" font-size="13"><tspan fill="{FOAM}" font-weight="700">::</tspan> <tspan fill="{TEXT}" font-weight="700">Retrieving packages...</tspan></text>']
    for i, (n, p) in enumerate(train):
        y = y0 + 48 + i * 22
        cells = 34
        done = round(cells * p / 100)
        bar = "#" * done + "-" * (cells - done)
        lines.append(
            f'<text x="36" y="{y}" font-size="13" xml:space="preserve" style="white-space:pre"><tspan fill="{TEXT}">{n:<16}</tspan><tspan fill="{SUBTLE}">  learning  </tspan>'
            f'<tspan fill="{MUTED}">[</tspan><tspan fill="{IRIS}" class="pb" style="animation-delay:{i * .25:.2f}s">{bar[:done]}</tspan><tspan fill="{HL}">{bar[done:]}</tspan><tspan fill="{MUTED}">]</tspan><tspan fill="{GOLD}"> {p:>3}%</tspan></text>')
    body = f'''
    {prompt(24, 62, "pacman -Qe | grep -v base")}
    {''.join(rows)}
    {''.join(lines)}
    {prompt(24, H - 22, "")}
    <rect class="cursor" x="58" y="{H - 34}" width="8" height="15" fill="{ROSE}"/>
'''
    css = '''
    .pb { animation: pb 2.4s ease-in-out infinite alternate; }
    @keyframes pb { from { opacity: .55 } to { opacity: 1 } }'''
    open(os.path.join(OUT, "pacman.svg"), "w").write(frame(W, H, "kitty — pacman", body, css))


# ------------------------------------------------------------ project windows
PROJECTS = [
    ("earlyfound", "EarlyFound", ["Watches company career pages and tells", "you the moment new roles go live."], ("TypeScript", "#3178c6"), "next.js · scraping · cron", "building", True),
    ("sip", "sip", ["Loyalty platform for small and", "mid-sized businesses."], ("TypeScript", "#3178c6"), "saas · rewards", "building", True),
    ("fyndwork", "fyndwork", ["Short-term micro-internships for", "students, matched fast."], ("TypeScript", "#3178c6"), "next.js · ★ 7", "shipped", False),
    ("quickbookus", "QuickBookUs", ["Appointment booking and scheduling", "for small businesses."], ("JavaScript", "#f1e05a"), "next.js · node · mongodb", "shipped", False),
    ("linkid", "linkid", ["Open source project under", "GSSoC '26 and NSoC '26."], ("TypeScript", "#3178c6"), "open source", "contributing", True),
    ("frontend-prep", "frontend-interview-prep", ["JS, React, machine coding and perf", "notes for frontend interviews."], ("JavaScript", "#f1e05a"), "guide · ★ 1", "shipped", False),
]


def project(slug, name, desc, lang, meta, status, active):
    W, H = 490, 168
    sc = {"building": GOLD, "shipped": FOAM, "contributing": IRIS}[status]
    body = f'''
    {prompt(18, 54, f"cd ~/projects/{slug} && cat README.md", 11.5)}
    <text x="18" y="86" font-size="{20 if len(name) < 16 else 17}" font-weight="800" fill="{TEXT}">{esc(name)}</text>
    <text x="18" y="110" font-size="12.5" fill="{SUBTLE}">{esc(desc[0])}</text>
    <text x="18" y="127" font-size="12.5" fill="{SUBTLE}">{esc(desc[1])}</text>
    <rect y="{H - 24}" width="{W}" height="24" fill="{SURF}"/>
    <rect y="{H - 24}" width="{len(status) * 7.2 + 20:.0f}" height="24" fill="{sc}"/>
    <text x="10" y="{H - 8}" font-size="11.5" font-weight="700" fill="{BASE}">{status.upper()}</text>
    <circle cx="{len(status) * 7.2 + 34:.0f}" cy="{H - 12}" r="4.5" fill="{lang[1]}"/>
    <text x="{len(status) * 7.2 + 44:.0f}" y="{H - 8}" font-size="11.5" fill="{TEXT}">{lang[0]}</text>
    <text x="{W - 12}" y="{H - 8}" font-size="11.5" text-anchor="end" fill="{MUTED}">{esc(meta)}</text>
'''
    open(os.path.join(OUT, "projects", f"{slug}.svg"), "w").write(frame(W, H, f"kitty — ~/projects/{slug}", body, active=active))


pacman()
for p in PROJECTS:
    project(*p)
print("ok")
