"""Static profile art in one pixel/terminal style (Rose Pine).

Writes assets/card.svg (pixel avatar + profile) and the assets/social-*.svg buttons.
These hold no live numbers: live GitHub data is written into README.md as text by
scripts/update_readme.py, so it never goes stale in GitHub's image cache.
usage: python3 scripts/gen_card.py assets
Needs Pillow.
"""
import io, os, sys
from xml.sax.saxutils import escape as esc

from PIL import Image, ImageEnhance

from github_api import USER, req

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"

MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono','Cascadia Code',Menlo,Consolas,'Liberation Mono',monospace"
BASE, SURF, OVER, HL = "#191724", "#1f1d2e", "#26233a", "#403d52"
LOVE, GOLD, ROSE, PINE, FOAM, IRIS, TEXT, MUTED, SUBTLE = (
    "#eb6f92", "#f6c177", "#ebbcba", "#31748f", "#9ccfd8", "#c4a7e7", "#e0def4", "#6e6a86", "#908caa")
W = 1000
FS, CH, LH = 14, 8.43, 22  # font size, approx mono char width, line height
PAD = 28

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
    for f, icon, label, handle, color in SOCIALS:
        with open(os.path.join(OUT, f"social-{f}.svg"), "w") as fh:
            fh.write(social(icon, label, handle, color))
    with open(os.path.join(OUT, "card.svg"), "w") as f:
        f.write(card())
