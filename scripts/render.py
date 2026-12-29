"""Draws the README artwork. Standard library only.

  python scripts/render.py            uses your GitHub calendar if GITHUB_TOKEN is set
  python scripts/render.py --sample   uses made-up activity, handy for previewing

Edit NAME, ROLE and LAYERS below to change the words in the pictures.
"""
import json, math, os, random, sys, urllib.request
from pathlib import Path

USER = os.environ.get("GITHUB_REPOSITORY_OWNER", "pmudassir")
NAME = ["Mudassir", "Mohammed"]
ROLE = "Lead software engineer in Kerala, India"
LAYERS = [
    ("Interface", ["React, Next.js, Vue, Nuxt", "React Native, Tailwind CSS"]),
    ("Services", ["Node.js, Express, Go, Python", "GraphQL, tRPC, OpenAI"]),
    ("Data", ["PostgreSQL, MongoDB", "Redis, Prisma"]),
    ("Platform", ["Docker, Kubernetes, AWS", "GitHub Actions, Vercel"]),
]

ROOT = Path(__file__).resolve().parent.parent
GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text())
P, COLS, ROWS = 11, 106, 48          # cell size, two columns per week, rows
W, H = P * COLS, P * ROWS

THEMES = {
    "dark": dict(
        sky=["#0c2836", "#0f3542", "#14474f", "#1f5f5f", "#3b7f70", "#77a57d", "#bcc583", "#efd383"],
        sun=["#ffe9a8", "#ffd978"], text="#f7f3df", role="#f7f3df", grid=("#04141c", .34),
        hills=[["#4d8f82", "#438477"], ["#2c6d66", "#26625c"], ["#174b49", "#134240"]],
        soil=["#0f3a30", "#0c3029", "#092620"],
        days=["#1b5a43", "#2f8554", "#54b05c", "#97d65f", "#e9f07c"],
        mist="#e8efcf", mist_o=.17,
        strata=[["#23694b", "#1f6045"], ["#a5472f", "#9b412b"], ["#74302a", "#6b2b27"], ["#38292f", "#32242a"]],
        ink=["#f7f3df"] * 4, coat="#e5533d", skin="#f2c9a0", dark="#0a1c22"),
    "light": dict(
        sky=["#8fd3dc", "#a0dadd", "#b3e1dc", "#c7e8d9", "#daeed4", "#ecf2cc", "#f8f0be", "#fee9a4"],
        sun=["#fffbe2", "#fff2b4"], text="#0d3b3e", role="#0d3b3e", grid=("#ffffff", .20),
        hills=[["#a3d3bd", "#98cbb4"], ["#6fb79a", "#65ad90"], ["#418f73", "#3a8569"]],
        soil=["#1f6a4c", "#1a5e43", "#15523b"],
        days=["#2c7d58", "#4aa565", "#7cc866", "#bbe268", "#f7f48b"],
        mist="#ffffff", mist_o=.38,
        strata=[["#2f8159", "#2b7953"], ["#c25a3c", "#b95337"], ["#94412f", "#8b3b2b"], ["#54404a", "#4c3943"]],
        ink=["#fffdf0"] * 4, coat="#d93f2b", skin="#d79c6c", dark="#12333a"),
}
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither(colors, t, r, c):
    x = max(0, min(len(colors) - 1, t * (len(colors) - 1)))
    i = int(x)
    if i < len(colors) - 1 and x - i > (BAYER[r % 4][c % 4] + .5) / 16:
        i += 1
    return colors[i]


def cells(grid):
    """Turn {(row, col): color} into one path per color, merging neighbours."""
    paths = {}
    for (r, c) in sorted(grid):
        col = grid[r, c]
        if grid.get((r, c - 1)) == col:
            continue
        n = 1
        while grid.get((r, c + n)) == col:
            n += 1
        paths.setdefault(col, []).append(f"M{c*P} {r*P}h{n*P}v{P}h-{n*P}z")
    return "".join(f'<path fill="{k}" d="{"".join(v)}"/>' for k, v in paths.items())


def text(s, x, y, size, fill, weight="800", track=0):
    out, k = [], size / 1000
    for ch in s:
        adv, d = GLYPHS[weight].get(ch, GLYPHS[weight][" "])
        if d:
            out.append(f'<path transform="translate({x:.1f} {y}) scale({k:g})" d="{d}"/>')
        x += (adv + track) * k
    return f'<g fill="{fill}">{"".join(out)}</g>'


def fetch_calendar():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    q = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar"
         "{weeks{contributionDays{contributionCount weekday}}}}}}")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": USER})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get("errors"):
        sys.exit(f"GitHub said: {data['errors']}")
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    out = [[0] * 7 for _ in weeks]
    for w, wk in zip(out, weeks):
        for d in wk["contributionDays"]:
            w[d["weekday"]] = d["contributionCount"]
    return ([[0] * 7] * 53 + out)[-53:]


def sample_calendar():
    rnd = random.Random(4)
    return [[max(0, int(rnd.gauss(4 + 5 * math.sin(w / 5) + 3 * math.sin(w / 2.3), 3))) if 0 < d < 6
             else max(0, int(rnd.gauss(0, 2))) for d in range(7)] for w in range(53)]


def wave(c, *terms):
    return sum(a * math.sin(c / l + p) for a, l, p in terms)


def front_ridge(cal):
    """Row of the ridge top for each column, plus a 0-4 level for each day."""
    base = [35.2 - wave(c, (1.7, 15, 4.2), (.8, 6.1, 1)) for c in range(COLS)]
    if not cal or not any(map(sum, cal)):
        return [round(b - 1.5 * math.sin(c / 19 + 3.6)) for c, b in enumerate(base)], None
    week = [sum(w) for w in cal]
    smooth = []
    for i in range(53):
        near = [(math.exp(-((i - j) / 1.8) ** 2), week[j]) for j in range(53)]
        smooth.append(sum(a * b for a, b in near) / sum(a for a, _ in near))
    lo, hi = min(smooth), max(smooth)
    tops = []
    for c, b in enumerate(base):
        x = min(52, c / 2)
        i = int(x)
        v = smooth[i] + (smooth[min(52, i + 1)] - smooth[i]) * (x - i)
        tops.append(round(b + 1.5 - 7 * ((v - lo) / (hi - lo) if hi > lo else 0)))
    active = sorted(n for w in cal for n in w if n)
    cut = [active[int(len(active) * q)] for q in (.25, .5, .75)]
    return tops, [[0 if not n else 1 + sum(n > k for k in cut) for n in w] for w in cal]


def trekker(t, tops):
    """A walker with a monsoon umbrella, following the ridge."""
    u = 4
    rows = ["...RRRRR...", ".RRRRRRRRR.", "RRRRRRRRRRR", "R....K....R", "....SK.....", "...KSS.....",
            "..OOTTK....", "..OOTTK....", "..OOTT.....", "....KK....."]
    legs = [["....KK.....", "...K..K....", "...K..K...."], ["....KK.....", "....KK.....", "....K.K...."]]
    pal = dict(R=t["coat"], K=t["dark"], S=t["skin"], T=t["text"] if t["text"] != t["dark"] else "#fff", O="#e8a33a")
    if t is THEMES["light"]:
        pal["T"] = "#fff6d8"
    px = lambda rs, y0: "".join(f'<path fill="{pal[ch]}" d="M{x*u} {(y+y0)*u}h{u}v{u}h-{u}z"/>'
                                for y, r in enumerate(rs) for x, ch in enumerate(r) if ch != ".")
    h, half = (len(rows) + 3) * u, 5 * u
    at = lambda c: f"translate({c*P + P//2 - half}px,{tops[c]*P - h}px)"
    a, b = 3, COLS - 5
    frames = "".join(f"{(c-a)/(b-a)*100:.2f}%{{transform:{at(c)}}}" for c in range(a, b + 1))
    css = (f"@keyframes walk{{{frames}}}@keyframes step{{50%{{opacity:0}}}}"
           "@keyframes drift{to{transform:translateX(-1166px)}}"
           f".w{{transform:{at(78)}}}.b{{opacity:0}}"
           "@media (prefers-reduced-motion:no-preference){"
           ".w{animation:walk 110s linear -78s infinite}"
           ".a{animation:step .8s steps(1) infinite}.b{animation:step .8s steps(1) -.4s infinite;opacity:1}"
           ".m{animation:drift 160s linear infinite}.n{animation-duration:240s}}")
    return css, f'<g class="w">{px(rows, 0)}<g class="a">{px(legs[0], 10)}</g><g class="b">{px(legs[1], 10)}</g></g>'


def mist(t, row, seed, cls):
    rnd, spans = random.Random(seed), []
    for i in range(5):
        c, n = i * 21 + rnd.randint(0, 8), rnd.randint(9, 17)
        spans += [(row, c, n), (row + 1, c - rnd.randint(2, 5), n + rnd.randint(3, 7)), (row + 2, c + 3, n - 3)]
    d = "".join(f"M{(c+o)*P} {r*P}h{n*P}v{P}h-{n*P}z" for o in (0, COLS) for r, c, n in spans)
    return f'<path class="m {cls}" fill="{t["mist"]}" opacity="{t["mist_o"]}" d="{d}"/>'


def svg(w, h, title, body, t, css=""):
    g, o = t["grid"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><title>{title}</title>'
            f'<style>{css}</style><defs><clipPath id="r"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
            f'<pattern id="g" width="{P}" height="{P}" patternUnits="userSpaceOnUse">'
            f'<path d="M0 {P-.75}H{P}M{P-.75} 0V{P}" stroke="{g}" stroke-opacity="{o}" stroke-width="1.5"/></pattern></defs>'
            f'<g clip-path="url(#r)">{body}</g></svg>\n')


def hero(t, cal):
    tops, days = front_ridge(cal)
    sky = {(r, c): dither(t["sky"], (r / 33) ** 2.1, r, c) for r in range(38) for c in range(COLS)}
    for (r, c) in sky:
        d = math.hypot(r - 20.5, c - 91)
        if d < 8.6:
            sky[r, c] = t["sun"][0 if d < 7.4 else 1]
    ridges = [
        [25 - wave(c, (3.4, 11, 2.2), (1.5, 4.3, 0)) - 5 * math.exp(-((c - 74) / 11) ** 2) + (7 if c < 60 else 0) * (1 - c / 60) for c in range(COLS)],
        [29 - wave(c, (2.3, 9, .6), (.9, 3.7, 2)) - 3 * math.exp(-((c - 101) / 9) ** 2) for c in range(COLS)],
        [32.5 - wave(c, (1.8, 12, 5), (.8, 4.9, 1)) for c in range(COLS)]]
    layers = []
    for top, (a, b) in zip(ridges, t["hills"]):
        layers.append(cells({(r, c): dither([a, b], (r - top[c]) / 9, r, c)
                             for c in range(COLS) for r in range(max(0, round(top[c])), 44)}))
    rnd, front = random.Random(9), {}
    for c in range(COLS):
        for r in range(tops[c], ROWS):
            k = r - tops[c]
            if k < 7:
                front[r, c] = t["days"][days[c // 2][k]] if days else t["days"][1 if k == 0 else 0]
                if not days and k and rnd.random() < k / 8:
                    front[r, c] = t["soil"][0]
            else:
                front[r, c] = dither(t["soil"], (k - 7) / 10, r, c)
    css, walker = trekker(t, tops)
    cover = f'<rect width="{W}" height="{H}" fill="url(#g)"/>'
    body = (cells(sky) + layers[0] + mist(t, 28, 1, "") + layers[1] + mist(t, 32, 2, "n") + layers[2]
            + cells(front) + cover
            + text(NAME[0], 48, 128, 126, t["text"], track=-28) + text(NAME[1], 48, 234, 126, t["text"], track=-28)
            + text(ROLE, 53, 285, 35, t["role"], "500") + walker)
    return svg(W, H, f"{' '.join(NAME)}. {ROLE}.", body, t, css)


def stack(t):
    band, head = 11, 2
    rows = band * len(LAYERS) + head
    g = {}
    for c in range(COLS):
        cuts = [round(head + i * band + wave(c, (.9, 9 + i, i * 2.1), (.6, 4.1, i))) for i in range(len(LAYERS))]
        for r in range(cuts[0], rows):
            i = sum(r >= k for k in cuts) - 1
            g[r, c] = dither(t["strata"][i % 4], (r - cuts[i]) / band, r, c)
            if i == 0 and r == cuts[0]:
                g[r, c] = t["days"][2]
    body = cells(g) + f'<path fill="url(#g)" d="{"".join(f"M{c*P} {min(r for r, k in g if k == c)*P}h{P}V{rows*P}h-{P}z" for c in range(COLS))}"/>'
    for i, (name, lines) in enumerate(LAYERS):
        y, ink = (head + i * band) * P, t["ink"][i % 4]
        body += text(name, 48, y + 78, 50, ink, track=-12)
        for j, line in enumerate(lines):
            body += text(line, 400, y + 58 + j * 45, 36, ink, "500")
    return svg(W, rows * P, "Stack, from the surface down", body, t)


if __name__ == "__main__":
    out = ROOT / "assets"
    cal = sample_calendar() if "--sample" in sys.argv else fetch_calendar()
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1])
    out.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (out / f"hero-{name}.svg").write_text(hero(theme, cal))
        (out / f"stack-{name}.svg").write_text(stack(theme))
