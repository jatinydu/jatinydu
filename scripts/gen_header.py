"""Hyprland/Arch rice header (Rose Pine). usage: python3 scripts/gen_header.py assets"""
import os, random, sys
from xml.sax.saxutils import escape

random.seed(11)
out = sys.argv[1]
os.makedirs(out, exist_ok=True)

MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono','Cascadia Code',Menlo,Consolas,'Liberation Mono',monospace"
# Rosé Pine
BASE, SURF, OVER, HL = "#191724", "#1f1d2e", "#26233a", "#403d52"
LOVE, GOLD, ROSE, PINE, FOAM, IRIS, TEXT, MUTED, SUBTLE = (
    "#eb6f92", "#f6c177", "#ebbcba", "#31748f", "#9ccfd8", "#c4a7e7", "#e0def4", "#6e6a86", "#908caa")

W, H = 1000, 450
G = 14  # hyprland gaps

ARCH = r"""                   -`
                  .o+`
                 `ooo/
                `+oooo:
               `+oooooo:
               -+oooooo+:
             `/:-:++oooo+:
            `/++++/+++++++:
           `/++++++++++++++:
          `/+++ooooooooooooo/`
         ./ooosssso++osssssso+`
        .oossssso-````/ossssss+`
       -osssssso.      :ssssssso.
      :osssssss/        osssso+++.
     /ossssssss/        +ssssooo/-
   `/ossssso+/:-        -:/+osssso+-
  `+sso+:-`                 `.-/+oso:
 `++:.                           `-/+/
 .`                                 `/""".split("\n")

INFO = [
    ("", "jatin@arch", None),
    ("", "──────────", None),
    ("OS", "Arch Linux x86_64", None),
    ("Host", "Raipur, India", None),
    ("Kernel", "fullstack-6.9-genai", None),
    ("Uptime", "since day one", None),
    ("Shell", "zsh + starship", None),
    ("WM", "Hyprland", None),
    ("Editor", "neovim (btw)", None),
    ("Stack", "TS · React · Next · Node", None),
    ("Data", "Postgres · Mongo · Redis", None),
    ("Ops", "Docker · Kubernetes", None),
    ("Arc", "GenAI agents / RAG", None),
    ("Quest", "EarlyFound", None),
    ("Fuel", "chai + ramen + lofi", None),
]


def window(x, y, w, h, title, active=False):
    stroke = 'url(#border)' if active else HL
    sw = 2 if active else 1.2
    return f'''
  <g transform="translate({x} {y})">
    <rect width="{w}" height="{h}" rx="12" fill="{BASE}" fill-opacity=".92"/>
    <rect width="{w}" height="26" rx="12" fill="{SURF}"/>
    <rect y="14" width="{w}" height="12" fill="{SURF}"/>
    <text x="14" y="17.5" font-size="11" fill="{MUTED}">{escape(title)}</text>
    <circle cx="{w - 18}" cy="13" r="4.5" fill="{LOVE}"/><circle cx="{w - 34}" cy="13" r="4.5" fill="{GOLD}"/><circle cx="{w - 50}" cy="13" r="4.5" fill="{FOAM}"/>
    <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="none" stroke="{stroke}" stroke-width="{sw}"/>
  </g>'''


def stars(n):
    s = []
    for _ in range(n):
        x, y = random.randint(0, W), random.randint(36, H)
        r = random.choice([0.6, 0.8, 1, 1.3])
        d = random.uniform(2, 5)
        s.append(f'<circle class="tw" style="animation-duration:{d:.1f}s;animation-delay:-{random.uniform(0, d):.1f}s" cx="{x}" cy="{y}" r="{r}" fill="{TEXT}"/>')
    return "".join(s)


def petals(n, x0, y0, w, h):
    p = []
    for _ in range(n):
        x = random.randint(x0 - 60, x0 + w)
        d = random.uniform(6, 12)
        dl = random.uniform(0, d)
        sc = random.uniform(.6, 1.2)
        col = random.choice([ROSE, LOVE, "#f5c2d4"])
        p.append(
            f'<g transform="translate({x} {y0 - 10})"><g class="petal" style="animation-duration:{d:.1f}s;animation-delay:-{dl:.1f}s">'
            f'<path transform="scale({sc:.2f})" d="M0 0 C3 -4 8 -3 7 1 C6 5 1 5 0 0Z" fill="{col}" fill-opacity=".9"/></g></g>')
    return "".join(p)


# ---- fastfetch window ----
AX, AY, AW, AH = G, 36 + G - 4, 572, H - 36 - 2 * G + 4
logo = "".join(
    f'<tspan x="16" dy="{0 if i == 0 else 12.6}">{escape(l)}</tspan>' for i, l in enumerate(ARCH))
info_lines = []
for i, (k, v, _) in enumerate(INFO):
    y = 52 + i * 18.2
    if i == 0:
        info_lines.append(f'<text x="282" y="{y}" font-size="14" font-weight="700"><tspan fill="{LOVE}">jatin</tspan><tspan fill="{TEXT}">@</tspan><tspan fill="{IRIS}">arch</tspan></text>')
    elif i == 1:
        info_lines.append(f'<text x="282" y="{y}" font-size="13" fill="{HL}">{v}</text>')
    else:
        info_lines.append(f'<text x="282" y="{y}" font-size="13"><tspan fill="{FOAM}" font-weight="700">{k}</tspan><tspan fill="{MUTED}">: </tspan><tspan fill="{TEXT}">{escape(v)}</tspan></text>')
blocks = "".join(
    f'<rect x="{282 + i * 26}" y="{52 + len(INFO) * 18.2 - 4}" width="22" height="13" rx="2" fill="{c}"/>'
    for i, c in enumerate([BASE, LOVE, GOLD, ROSE, PINE, FOAM, IRIS, TEXT]))
fastfetch = f'''
  <g transform="translate({AX} {AY})">
    <text y="46" font-size="11" fill="url(#archg)" xml:space="preserve" style="white-space:pre">{logo}</text>
    {''.join(info_lines)}
    {blocks}
    <text x="16" y="{AH - 22}" font-size="13"><tspan fill="{FOAM}">~</tspan> <tspan fill="{IRIS}">❯</tspan> <tspan fill="{TEXT}">git commit -m "ship it" &amp;&amp; git push</tspan></text>
    <rect class="cursor" x="352" y="{AH - 34}" width="8" height="15" fill="{ROSE}"/>
  </g>'''

# ---- wallpaper window (Japan) ----
BX, BY, BW, BH = AX + AW + G, AY, W - (AX + AW + G) - G, 236
sunx, suny = BW / 2 + 40, 150
stripes = "".join(f'<rect x="{sunx - 70}" y="{suny + 8 + k * 11}" width="140" height="{2 + k * 1.3:.1f}" fill="url(#sky)"/>' for k in range(6))
japan = f'''
  <g transform="translate({BX} {BY})">
    <clipPath id="bclip"><rect y="26" width="{BW}" height="{BH - 26}" rx="0"/></clipPath>
    <g clip-path="url(#bclip)">
      <rect y="26" width="{BW}" height="{BH - 26}" fill="url(#sky)"/>
      <circle cx="{sunx}" cy="{suny}" r="64" fill="url(#sun)"/>
      {stripes}
      <path d="M{sunx - 200} {BH} L{sunx - 70} 160 Q{sunx - 50} 148 {sunx - 30} 160 L{sunx + 110} {BH} Z" fill="#2a2540"/>
      <path d="M{sunx - 70} 160 Q{sunx - 50} 148 {sunx - 30} 160 L{sunx - 18} 172 L{sunx - 34} 168 L{sunx - 46} 176 L{sunx - 58} 167 L{sunx - 76} 174 Z" fill="{TEXT}" fill-opacity=".9"/>
      <rect y="{BH - 22}" width="{BW}" height="22" fill="#151320"/>
      <g transform="translate(40 116)" fill="{LOVE}">
        <path d="M-10 0 Q40 -10 90 0 L90 7 Q40 -2 -10 7Z"/>
        <rect x="0" y="14" width="80" height="6"/>
        <rect x="10" y="4" width="8" height="{BH - 116 - 22 - 4 + 2}"/>
        <rect x="62" y="4" width="8" height="{BH - 116 - 22 - 4 + 2}"/>
        <rect x="36" y="6" width="8" height="10"/>
      </g>
      <text x="{BW - 22}" y="42" font-size="20" fill="{TEXT}" fill-opacity=".85" text-anchor="start" style="writing-mode:vertical-rl">夢を追う</text>
      {petals(16, 0, 26, BW, BH)}
    </g>
  </g>'''

# ---- whoami window ----
CX, CY, CW, CH = BX, BY + BH + G, BW, AY + AH - (BY + BH + G)
whoami = f'''
  <g transform="translate({CX} {CY})">
    <text x="18" y="46" font-size="12" fill="{MUTED}"><tspan fill="{IRIS}">❯</tspan> whoami</text>
    <g transform="translate(18 84)">
      <text class="nm g1" fill="{FOAM}">JATIN KUMAR</text>
      <text class="nm g2" fill="{LOVE}">JATIN KUMAR</text>
      <text class="nm" fill="url(#ink)">JATIN KUMAR</text>
    </g>
    <text x="20" y="108" font-size="15" fill="{ROSE}" letter-spacing="2">ジャティン・クマール</text>
    <text x="20" y="127" font-size="11.5" fill="{SUBTLE}">full-stack dev · genai explorer · oss</text>
  </g>'''

# ---- waybar ----
ws = []
for i, k in enumerate("一二三四五"):
    x = 18 + i * 30
    if i == 1:
        ws.append(f'<rect x="{x - 4}" y="7" width="26" height="20" rx="10" fill="{IRIS}"/><text x="{x + 9}" y="22" font-size="13" text-anchor="middle" fill="{BASE}" font-weight="700">{k}</text>')
    else:
        ws.append(f'<text x="{x + 9}" y="22" font-size="13" text-anchor="middle" fill="{MUTED}">{k}</text>')
bars = "".join(f'<rect class="eq" style="animation-delay:-{i * .17:.2f}s" x="{W - 238 + i * 5}" y="10" width="3" height="14" fill="{FOAM}"/>' for i in range(6))
waybar = f'''
  <rect x="{G - 4}" y="6" width="{W - 2 * G + 8}" height="34" rx="10" fill="{SURF}" fill-opacity=".95" stroke="{HL}"/>
  <g transform="translate({G - 4} 6)">{''.join(ws)}
    <text x="182" y="22" font-size="12" fill="{SUBTLE}">│  <tspan fill="{TEXT}">hyprland</tspan></text>
  </g>
  <text x="{W / 2}" y="28" font-size="12.5" text-anchor="middle" fill="{TEXT}"><tspan fill="{LOVE}">◆</tspan> 開発中 <tspan fill="{MUTED}">— building in public</tspan></text>
  <g transform="translate(0 6)">{bars}</g>
  <text x="{W - 200}" y="28" font-size="12" fill="{SUBTLE}">lofi</text>
  <text x="{W - 158}" y="28" font-size="12" fill="{GOLD}">☕ 100%</text>
  <text x="{W - G - 8}" y="28" font-size="12" text-anchor="end" fill="{TEXT}">03:14</text>
'''

header = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <style>
    text {{ font-family: {MONO}; }}
    .tw {{ animation: tw 3s ease-in-out infinite; }}
    @keyframes tw {{ 50% {{ opacity: .15 }} }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0 }} }}
    .petal {{ animation-name: fall; animation-timing-function: linear; animation-iteration-count: infinite; }}
    @keyframes fall {{
      0% {{ transform: translate(0,0) rotate(0deg); opacity: 0 }}
      10% {{ opacity: 1 }}
      100% {{ transform: translate(70px,230px) rotate(540deg); opacity: .2 }}
    }}
    .nm {{ font-size: 40px; font-weight: 800; letter-spacing: 3px; }}
    .g1 {{ animation: g1 4s steps(1) infinite; opacity: 0 }}
    .g2 {{ animation: g2 4s steps(1) infinite; opacity: 0 }}
    @keyframes g1 {{ 0%,88%,100% {{ opacity:0; transform:none }} 90% {{ opacity:.8; transform:translate(-3px,1px) }} 94% {{ opacity:.8; transform:translate(3px,-1px) }} }}
    @keyframes g2 {{ 0%,88%,100% {{ opacity:0; transform:none }} 91% {{ opacity:.8; transform:translate(3px,-1px) }} 95% {{ opacity:.8; transform:translate(-2px,1px) }} }}
    .eq {{ transform-box: fill-box; transform-origin: bottom; animation: eq .9s ease-in-out infinite alternate; }}
    @keyframes eq {{ from {{ transform: scaleY(.25) }} to {{ transform: scaleY(1) }} }}
  </style>
  <defs>
    <linearGradient id="wall" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#14121f"/><stop offset=".6" stop-color="{BASE}"/><stop offset="1" stop-color="#2a1f3d"/>
    </linearGradient>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1f1a33"/><stop offset=".55" stop-color="#4a2f5c"/><stop offset="1" stop-color="#b4637a"/>
    </linearGradient>
    <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{GOLD}"/><stop offset="1" stop-color="{LOVE}"/>
    </linearGradient>
    <linearGradient id="archg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{FOAM}"/><stop offset="1" stop-color="{IRIS}"/>
    </linearGradient>
    <linearGradient id="ink" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{TEXT}"/><stop offset="1" stop-color="{ROSE}"/>
    </linearGradient>
    <linearGradient id="border" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{IRIS}"/><stop offset="1" stop-color="{LOVE}"/>
    </linearGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#wall)"/>
    {stars(70)}
    {waybar}
    {window(AX, AY, AW, AH, "kitty — fastfetch", active=True)}
    {fastfetch}
    {window(BX, BY, BW, BH, "swww — 夕焼け.png")}
    {japan}
    {window(CX, CY, CW, CH, "nvim — whoami.md")}
    {whoami}
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="{HL}"/>
</svg>
'''

FW, FH = 1000, 64
row = "ビルド ✦ BUILD ✦ シップ ✦ SHIP ✦ 学ぶ ✦ LEARN ✦ 繰り返す ✦ REPEAT ✦ "
footer = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{FW}" height="{FH}" viewBox="0 0 {FW} {FH}">
  <style>
    text {{ font-family: {MONO}; }}
    .m {{ animation: m 26s linear infinite; }}
    @keyframes m {{ from {{ transform: translateX(0) }} to {{ transform: translateX(-800px) }} }}
  </style>
  <defs><clipPath id="c"><rect width="{FW}" height="{FH}" rx="12"/></clipPath></defs>
  <g clip-path="url(#c)">
    <rect width="{FW}" height="{FH}" fill="{BASE}"/>
    <g class="m">
      <text y="39" font-size="16" letter-spacing="3" fill="{IRIS}">
        <tspan x="0" textLength="780" lengthAdjust="spacing">{row}</tspan><tspan x="800" textLength="780" lengthAdjust="spacing">{row}</tspan><tspan x="1600" textLength="780" lengthAdjust="spacing">{row}</tspan>
      </text>
    </g>
  </g>
  <rect x=".5" y=".5" width="{FW - 1}" height="{FH - 1}" rx="12" fill="none" stroke="{HL}"/>
</svg>
'''

open(os.path.join(out, "header.svg"), "w").write(header)
print("ok")
