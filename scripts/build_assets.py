"""Render the animated SVGs under assets/silk/ that the profile README shows.

    pip install fonttools brotli   # optional: each image then embeds only the glyphs it uses
    python scripts/build_assets.py

The theme is the portfolio's black silk. The hero, the footer and every
section head are cut from the same sheet of satin, and it flows: silk.py
renders a strip of cloth that repeats exactly, and each image slides it along
the grain forever, so the folds drift past as they do on the portfolio. The
panels between are satin black with ice-white words, and a slow band of light
crosses each one in turn, as it does over the portfolio's silk.

There is one edition for both of GitHub's themes: the satin is dark either way.
GitHub images can't react to hover or scroll, so everything loops on its own.
Edit the text below and re-run; the output is deterministic, so unchanged
content produces identical files. Live GitHub numbers are drawn separately by
build_stats.py, which a scheduled workflow runs.
"""

from __future__ import annotations

import base64
import math
import random
from pathlib import Path

import silk
from theme import (
    C, EDITIONS, MONO_W, SANS, SERIF, SWIPE_CSS, TRACK, discrete, display, display_width, document, esc,
    frame, highlight, kicker, kicker_width, mono, mono_width, num, sans, sheen, text_width, use, wrap,
)

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SATIN_BASE = "#030305"  # under the cloth, while its image decodes

# ── content ────────────────────────────────────────────────────────────────
NAME = "Deepak Kumar Behera"
STATUS = "Open to work · Jalandhar, Punjab"
HEADLINE = ("Data science is my craft.", "AI is my obsession.")  # set on one line; the second part is marked
LEDE = "I build ML models, LLM apps and AI agents, from raw data to something you can use."

# The statement is Deepak's own, as (text, stressed) runs; it is wrapped to the column.
STATEMENT = [
    ("Data science with ", False), ("AI layered in", True), (" is where I spend most of my time. I like ", False),
    ("messy problems", True), (", interesting patterns, and the feeling of ", False),
    ("finally figuring something out", True), (" after staring at it for way too long.", False),
]
CLOSING = "There’s always something new to figure out."
# (label, value, optional aside beneath)
PROFILE = [
    ("Studying", "B.Tech CSE · Data Science & AI", None),
    ("Works with", "Python · SQL · AI / ML · Power BI", "…and whatever catches my curiosity"),
    ("Interests", "AI · data · psychology · how things work · new ideas", None),
    ("Drawn to", "automation · systems · things that shouldn't work but do", None),
    ("Off the clock", "Gaming · movies · music · exploring · traveling", "…and pretending I'll sleep early"),
]

SECTIONS = [  # (file, index, title)
    ("work", "01", "Selected work"),
    ("earlier", "02", "Earlier builds"),
    ("about", "03", "About"),
    ("wins", "04", "Wins"),
    ("toolkit", "05", "Toolkit"),
    ("activity", "06", "On GitHub"),
    ("connect", "07", "Let's talk"),
]

PROJECTS = [
    dict(slug="finsight", title="FinSight", label="Multi-agent · research",
         viz="agents", live=True, tags=["Python", "FastAPI", "pgvector", "409 tests"],
         blurb="Research copilot for 26 Indian IT, AI and fintech companies. Code checks every "
               "cited figure, and it abstains when it can't."),
    dict(slug="darklytics", title="Darklytics", label="Data · ML · quick commerce",
         viz="heat", live=True, tags=["Python", "pandas", "LightGBM", "vanilla JS"],
         blurb="610,789 price, stock and ETA rows across four quick-commerce apps, "
               "LightGBM forecasts and an analyst that cites its sources."),
    dict(slug="upi-risk-desk", title="UPI Risk Desk", label="Team · #1 Best Pipeline",
         viz="ring", team=["A", "I", "P", "D"], tags=["Python", "pandas", "NetworkX", "ECharts"],
         blurb="A five-agent LLM risk desk on a graph fraud pipeline that found 121 dispute rings "
               "in 20K UPI payments."),
    dict(slug="broadbridge", title="BroadBridge", label="AI · fintech",
         viz="fan", live=True, tags=["TypeScript", "React", "Node.js", "239 tests"],
         blurb="Agentic wealth navigator. A shared TypeScript engine runs Monte Carlo projections "
               "in the browser and on the server."),
    dict(slug="ner-saferoute", title="NER SafeRoute", label="Geospatial · ML · SIH",
         viz="route", live=True, tags=["FastAPI", "PostGIS", "React", "Leaflet"],
         blurb="Routes trucks by risk instead of distance: 3,447 mountain road segments scored, "
               "live hazard feeds and a vehicle-aware A*."),
    dict(slug="lifeline", title="LifeLine", label="Team · C++17 · algorithms",
         viz="city", team=["I", "H", "P", "D"], tags=["C++17", "React", "Vite", "96/96 tests"],
         blurb="Disaster-response simulator for a 40-node city: Dijkstra, A*, max-flow evacuation "
               "and Tarjan bridges, all from scratch."),
]

# Where it started: the older repositories.
EARLIER = [
    dict(slug="krishimitra", title="KrishiMitra", label="Gen AI · agritech",
         viz="chat", live=True, tags=["Node.js", "Express", "Gemini", "vanilla JS"],
         blurb="AI farming companion in Hindi and English: crop advice, live weather, "
               "mandi prices and government schemes."),
    dict(slug="agriflow", title="AgriFlow AI", label="Data · forecasting",
         viz="yield", live=True, tags=["Python", "Streamlit", "scikit-learn", "Plotly"],
         blurb="Crop and food-security analytics for 68 countries and 22 crops, with "
               "a RandomForest outlook and yield ranges."),
    dict(slug="deadlock-lab", title="Deadlock Runtime Lab", label="Operating systems",
         viz="cycle", live=True, tags=["React 19", "Vite", "Express 5", "SQLite"],
         blurb="A resource-allocation graph you can run: a deterministic scheduler "
               "exposes contention and DFS finds the deadlock."),
    dict(slug="echo-voice-studio", title="Echo Voice Studio", label="Voice · AI assistant",
         viz="voice", live=True, tags=["Python", "JavaScript", "speech", "zero dependencies"],
         blurb="Think out loud: an assistant files each thought into the right note, "
               "and spoken reminders become tasks."),
]

WINS = [  # (badge, title, detail)
    ("Top 10", "Algo Arena", "Hackathon"),
    ("Top 30", "CodeXtreme 4.0", "Java coding contest · LPU & iamneo · Mar 2026"),
    ("PMO", "Letter of Appreciation", "Pariksha Pe Charcha · PMO India · Jul 2022"),
]
CERTIFICATES = ["Oracle × 3", "AWS", "IBM", "Infosys Springboard", "HackerRank", "Nasscom"]

# The toolkit as a turning map: (cluster, short tag, skills, the skill a lock-on features).
# Clusters take the SERIES colours in this order. Where a featured skill ships is read
# from the project cards' tags above, so it stays true.
CLUSTERS = [
    ("AI & agents", "AI", ["Claude", "Gemini", "Groq", "Agentic AI"], "Gemini"),
    ("Machine learning", "ML", ["PyTorch", "TensorFlow", "scikit-learn", "LightGBM", "Keras"], "LightGBM"),
    ("Data science", "DATA", ["pandas", "NumPy", "NetworkX", "Jupyter"], "pandas"),
    ("Analytics & BI", "BI", ["Power BI", "Tableau", "Plotly", "Streamlit", "ECharts"], "Streamlit"),
    ("Data stores", "STORES", ["SQL", "PostgreSQL", "pgvector", "PostGIS", "DuckDB"], "pgvector"),
    ("Languages", "LANG", ["Python", "Java", "C++", "JavaScript", "TypeScript"], "Python"),
    ("Build & ship", "SHIP", ["React", "FastAPI", "Node.js", "Docker", "Git"], "React"),
]

LINKS = [  # (file, icon, title, detail)
    ("portfolio", "globe", "Portfolio", "deepak17kb.github.io"),
    ("linkedin", "user", "LinkedIn", "in/deepak-kumarbehera"),
    ("cv", "doc", "CV", "résumé · PDF"),
    ("github", "branch", "Follow on GitHub", "@Deepak17kb"),
]

CLOSERS = [
    "I am the one who codes.",
    "Still building, still learning.",
    "Every project is a step forward.",
    "Punjab to the world, one commit at a time.",
]

# ── shared motion ──────────────────────────────────────────────────────────
RISE = (
    ".rise{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}"
    "@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
    ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2.4s ease-out infinite both}"
    "@keyframes ping{0%{transform:scale(1);opacity:.7}70%,100%{transform:scale(2.6);opacity:0}}"
    ".blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    ".fadein{animation:fadein .9s ease both}@keyframes fadein{from{opacity:0}to{opacity:1}}"
) + SWIPE_CSS


def path_from(points) -> str:
    return "M" + "L".join(f"{num(x)},{num(y)}" for x, y in points)


def icon_path(name: str) -> str:
    return {
        "user": "M0,-2A4.5,4.5 0 1 0 0,-11A4.5,4.5 0 1 0 0,-2ZM-9,10C-9,4 -5,1 0,1C5,1 9,4 9,10",
        "branch": "M-5,-4.4V5.4M6,-0.4C6,4 -5,2 -5,5.4M-2.4,-7A2.6,2.6 0 1 1 -7.6,-7A2.6,2.6 0 1 1 -2.4,-7"
                  "M-2.4,8A2.6,2.6 0 1 1 -7.6,8A2.6,2.6 0 1 1 -2.4,8M8.6,-3A2.6,2.6 0 1 1 3.4,-3A2.6,2.6 0 1 1 8.6,-3",
        "globe": "M10,0A10,10 0 1 1 -10,0A10,10 0 1 1 10,0ZM-10,0H10M0,-10C-5.5,-5 -5.5,5 0,10M0,-10C5.5,-5 5.5,5 0,10",
        "doc": "M-6.5,-10H3L8,-5V10H-6.5ZM3,-10V-5H8M-3,-1H4.5M-3,3H4.5M-3,7H1.5",
    }[name]


def square(x, y, s, **attrs) -> str:
    """A square of side s centred on (x, y)."""
    extra = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<rect x="{num(x - s / 2)}" y="{num(y - s / 2)}" width="{num(s)}" height="{num(s)}"{extra}/>'


# ── the satin: the portfolio's black silk, sliding along its grain ─────────
def satin(name: str, w: int, h: int, *, phase: float = 0.0) -> tuple[str, str]:
    """The flowing cloth and the mask that quiets it under the words. Returns (css, svg).

    The strip is laid on the image tilted to the grain and slid along it by exactly one period per loop, so the
    loop has no seam. `phase` starts the flow part-way through, in seconds, so neighbouring images differ.
    """
    jpeg, m, quiet = silk.load(name)
    gx, gy = m["grain"]
    k = m["ref"] / (gx * gx + gy * gy)
    ds = m["ds"]
    # strip pixel (u, v) -> grain (p0 + u*ds, q1 - v*ds) -> cloth -> screen (w/2 + ref*x, h/2 - ref*y)
    matrix = (k * gx * ds, -k * gy * ds, k * gy * ds, k * gx * ds,
              w / 2 + k * (gx * m["p0"] - gy * m["q1"]), h / 2 - k * (gy * m["p0"] + gx * m["q1"]))
    cls = f"flow-{name}"
    css = (f".{cls}{{animation:{cls} {m['seconds']:.3f}s linear -{phase:.2f}s infinite}}"
           f"@keyframes {cls}{{to{{transform:translateX(-{m['period_px']:.3f}px)}}}}")
    svg = (f'<g transform="matrix({",".join(f"{v:.5f}" for v in matrix)})">'
           f'<image class="{cls}" href="data:image/jpeg;base64,{base64.b64encode(jpeg).decode()}"'
           f' width="{m["width"]}" height="{m["height"]}" preserveAspectRatio="none"/></g>'
           f'<image href="data:image/png;base64,{base64.b64encode(quiet).decode()}" width="{w}" height="{h}"'
           ' preserveAspectRatio="none"/>')
    return css, svg


# ── hero: the name on black satin ──────────────────────────────────────────
def hero() -> str:
    W, H = 1200, 380
    defs, _, _ = frame(W, H, "hero")
    css, cloth = satin("hero", W, H)
    band_css, band = sheen(W, H, delay=3, period=22, strength=1.2)
    css += band_css + RISE
    x0 = 64
    out = [f'<rect width="{W}" height="{H}" fill="{SATIN_BASE}"/>', '<g clip-path="url(#hero-clip)">', cloth, band]

    out.append(f'<g class="rise" style="animation-delay:.2s">'
               + square(x0 + 3.5, 92, 7, fill=C.LIVE, opacity="0", **{"class": "ping"})
               + square(x0 + 3.5, 92, 7, fill=C.LIVE) + kicker(x0 + 18, 96, STATUS, 10.5, C.SUB) + "</g>")
    assert display_width(NAME, 58) < 660, "the name runs into the satin's bright side"
    out.append(f'<g class="rise" style="animation-delay:.45s">{display(x0, 178, NAME, 58, C.TEXT)}</g>')

    first, second = HEADLINE
    lead = first + " "
    size = 27
    x_mark = x0 + display_width(lead, size, weight=600)
    w_mark = display_width(second.rstrip("."), size, weight=600)  # the full stop's spacing stays unmarked
    assert x_mark + display_width(second, size, weight=600) < 680, "the headline is too wide"
    out.append(highlight(x_mark, 232, w_mark, size, delay=1.6))
    out.append(f'<g class="rise" style="animation-delay:.75s">'
               f'<text x="{x0}" y="232" font-family="{SERIF}" font-size="{size}"'
               f' font-weight="600" letter-spacing="{num(TRACK * size)}" fill="{C.SUB}"'
               f' xml:space="preserve">{esc(lead)}<tspan fill="{C.TEXT}">{esc(second)}</tspan></text></g>')
    assert text_width(LEDE, 16) < 640, "the lede is too wide"
    out.append(f'<g class="rise" style="animation-delay:1s">{sans(x0, 272, LEDE, 16, C.MUTED)}</g>')
    out.append("</g>")
    label = (f"{NAME}. {first} {second} {LEDE} {STATUS}. Behind the words, the black satin from my portfolio "
             "flows slowly past and catches the light.")
    return document(W, H, "".join(out), label=label, css=css, defs=defs)


# ── section heads: a ribbon of the same satin, and a headline ─────────────
def section(n: int, index: str, title: str) -> str:
    W, H = 1200, 72
    defs, _, border = frame(W, H, "sec")
    css, cloth = satin("ribbon", W, H, phase=n * 9.4)
    css += RISE
    out = [
        f'<rect width="{W}" height="{H}" fill="{SATIN_BASE}"/><g clip-path="url(#sec-clip)">', cloth,
        f'<g class="rise" style="animation-delay:.2s">{mono(32, 43, index, 12, C.ACCENT, weight=600)}</g>',
        f'<g class="rise" style="animation-delay:.3s">{display(64, 46, title, 26, C.TEXT, weight=700)}</g>',
        "</g>", border,
    ]
    assert 64 + display_width(title, 26, weight=700) < 0.4 * W, f"{title} runs out of the quiet side"
    return document(W, H, "".join(out), label=f"{index} · {title}", css=css, defs=defs)


# ── project cards ──────────────────────────────────────────────────────────
CARD_CSS = (
    ".draw{stroke-dasharray:1 1;animation:draw 8s cubic-bezier(.5,0,.2,1) infinite both}"
    "@keyframes draw{0%{stroke-dashoffset:1}40%{stroke-dashoffset:0}88%{stroke-dashoffset:0;opacity:1}"
    "100%{stroke-dashoffset:0;opacity:0}}"
    ".fade{animation:fade 8s ease infinite both}@keyframes fade{0%,30%{opacity:0}45%,88%{opacity:1}100%{opacity:0}}"
    ".pop{transform-box:fill-box;transform-origin:center;animation:pop 8s ease infinite both}"
    "@keyframes pop{0%,38%{transform:scale(0)}44%{transform:scale(1.3)}48%,88%{transform:scale(1);opacity:1}100%{opacity:0}}"
    ".grow{transform-box:fill-box;transform-origin:50% 100%;animation:grow 8s cubic-bezier(.3,.7,.2,1) infinite both}"
    "@keyframes grow{0%{transform:scaleY(0)}25%,88%{transform:scaleY(1);opacity:1}100%{opacity:0}}"
    ".hold{animation:hold 8s infinite both}@keyframes hold{0%,88%{opacity:1}100%{opacity:0}}"
)


def viz_fan(a, rnd):
    """BroadBridge: Monte Carlo paths fan out towards a goal."""
    steps = 38
    xs = [10 + i * 10 for i in range(steps + 1)]
    walks = []
    for _ in range(18):
        y, ys = 54.0, [54.0]
        for _ in range(steps):
            y = min(62.0, max(8.0, y + rnd.gauss(-0.62, 2.3)))
            ys.append(y)
        walks.append(ys)
    cols = [sorted(c) for c in zip(*walks)]
    lo, mid, hi = [c[3] for c in cols], [c[9] for c in cols], [c[-4] for c in cols]
    band = path_from(zip(xs, hi)) + "L" + "L".join(f"{num(x)},{num(y)}" for x, y in zip(reversed(xs), reversed(lo))) + "Z"
    svg = [
        f'<path d="M0,20H392" stroke="{C.MUTED}" stroke-dasharray="3 4" opacity=".6"/>',
        mono(10, 15, "goal", 9, C.MUTED),
        f'<path d="{band}" fill="{a}" fill-opacity=".12" class="fade"/>',
    ]
    svg += [f'<path d="{path_from(zip(xs, w))}" pathLength="1" class="draw" fill="none" stroke="{a}"'
            f' stroke-opacity=".28" style="animation-delay:{num(i * 0.04)}s"/>' for i, w in enumerate(walks)]
    svg.append(f'<path d="{path_from(zip(xs, mid))}" pathLength="1" class="draw" fill="none" stroke="{a}"'
               f' stroke-width="2.2" style="animation-delay:.3s"/>')
    svg.append(f'<rect x="{xs[-1] - 3.5}" y="{num(mid[-1] - 3.5)}" width="7" height="7" fill="{a}" class="pop"/>')
    svg.append(mono(382, 62, "monte carlo · p20–p80", 9, C.SUB, anchor="end"))
    return "".join(svg)


def viz_route(a, rnd):
    """NER SafeRoute: the risk-aware route bends around a landslide zone."""
    route = "M18,48C70,70 150,70 206,60C262,50 320,50 374,20"
    svg = []
    for k, (amp, base) in enumerate(((6, 14), (7, 34), (5, 56))):
        pts = [(x, base + amp * math.sin(x / 38 + k * 1.7)) for x in range(0, 400, 8)]
        svg.append(f'<path d="{path_from(pts)}" fill="none" stroke="{C.SUB}" stroke-opacity=".14"/>')
    svg += [
        f'<path d="M18,48L374,20" stroke="{C.HOT}" stroke-opacity=".55" stroke-dasharray="3 4"/>',
        f'<circle cx="200" cy="31" r="15" fill="{C.HOT}" fill-opacity=".12"/>',
        f'<path transform="translate(200,31)" d="M0,-7L7,5H-7ZM0,-2.5V1M0,2.8V3.2" fill="none" stroke="{C.HOT}"'
        ' stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>',
        mono(200, 10, "landslide risk", 8.5, C.HOT, anchor="middle"),
        f'<path d="{route}" pathLength="1" class="draw" fill="none" stroke="{a}" stroke-width="2"/>',
        f'<rect x="13.5" y="43.5" width="9" height="9" fill="{C.PANEL}" stroke="{a}" stroke-width="1.6"/>',
        f'<rect x="369.5" y="15.5" width="9" height="9" fill="{a}"/>',
        f'<rect x="-3" y="-3" width="6" height="6" fill="{C.TEXT}" class="hold"><animateMotion dur="8s"'
        f' repeatCount="indefinite" path="{route}" keyPoints="0;0;1;1" keyTimes="0;.06;.42;1" calcMode="linear"/></rect>',
        mono(386, 62, "risk-aware A*", 9, C.SUB, anchor="end"),
    ]
    return "".join(svg)


def viz_ring(a, rnd):
    """UPI Risk Desk: a cycle of accounts lights up and is flagged as a ring."""
    css = (
        "<style>.rp{fill:none;stroke-width:2.2;stroke-linecap:round;stroke-dasharray:18 82;"
        "animation:rp 8s linear infinite both}"
        "@keyframes rp{0%{stroke-dashoffset:18;opacity:1}6%{stroke-dashoffset:-100;opacity:1}6.1%,100%{opacity:0}}"
        "</style>"
    )
    ring = [(196, 17), (238, 22), (250, 49), (210, 58), (178, 39)]
    others = [(20, 24), (52, 52), (86, 20), (118, 44), (146, 16), (292, 18), (320, 48), (352, 24), (378, 54), (150, 60)]
    links = [(0, 1), (1, 2), (2, 3), (3, 4), (3, 9), (4, 1)]
    bridges = [((118, 44), ring[4]), ((146, 16), ring[0]), (ring[1], (292, 18)), (ring[2], (320, 48))]
    cycle = [path_from((ring[i], ring[(i + 1) % len(ring)])) for i in range(len(ring))]
    hull = path_from(ring) + "Z"
    svg = [css, f'<g stroke="{C.MUTED}" stroke-opacity=".5">']
    svg += [f'<path d="{path_from((others[i], others[j]))}"/>' for i, j in links]
    svg += [f'<path d="{path_from((u, v))}"/>' for u, v in bridges]
    svg += [f'<path d="{path_from(((292, 18), (320, 48)))}"/><path d="{path_from(((320, 48), (352, 24)))}"/>'
            f'<path d="{path_from(((352, 24), (378, 54)))}"/>']
    svg += [f'<path d="{d}"/>' for d in cycle] + ["</g>"]
    svg += [f'<path d="{d}" pathLength="100" class="rp" stroke="{a}" style="animation-delay:{num(i * 0.48)}s"/>'
            for i, d in enumerate(cycle)]
    svg += [f'<circle cx="{x}" cy="{y}" r="3.2" fill="{C.PANEL}" stroke="{C.SUB}" stroke-width="1.2"/>' for x, y in others]
    svg += [f'<circle cx="{x}" cy="{y}" r="4" fill="{C.PANEL}" stroke="{a}" stroke-width="1.5"/>' for x, y in ring]
    svg.append(f'<g class="fade"><path d="{hull}" fill="{C.HOT}" fill-opacity=".1" stroke="{C.HOT}" stroke-width="1.5"'
               ' stroke-linejoin="round"/>'
               + "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="{C.HOT}"/>' for x, y in ring)
               + mono(386, 12, "ring flagged · 5 accounts", 9, C.HOT, anchor="end") + "</g>")
    return "".join(svg)


def viz_agents(a, rnd):
    """FinSight: a question runs through the planner and three agents; code verifies the answer."""
    T = 8.0

    def window(t0, t1):
        return f'keyTimes="0;{t0 / T:.4f};{t1 / T:.4f};1"'

    def pulse(path, t0, t1):
        return (f'<rect x="-2.6" y="-2.6" width="5.2" height="5.2" fill="{a}" opacity="0">'
                f'<animateMotion dur="{num(T)}s" repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1"'
                f' {window(t0, t1)} calcMode="linear"/>'
                f'<animate attributeName="opacity" values="0;1;0;0" {window(t0, t1)} dur="{num(T)}s"'
                ' calcMode="discrete" repeatCount="indefinite"/></rect>')

    def lit(t0, t1):
        return (f'<animate attributeName="stroke" values="{C.LINE};{a};{C.LINE}" keyTimes="0;{t0 / T:.4f};{t1 / T:.4f}"'
                f' dur="{num(T)}s" calcMode="discrete" repeatCount="indefinite"/>')

    def box(x, y, w, h, label, t0, t1, *, size=10, stroke=None):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{C.PANEL}" stroke="{stroke or C.LINE}"'
                f' stroke-width="1.3">{lit(t0, t1)}</rect>'
                + mono(x + w / 2, y + h / 2 + size * 0.36, label, size, C.TEXT, anchor="middle"))

    fan_out = ["M92,34C107,34 107,16 122,16", "M92,34H122", "M92,34C107,34 107,52 122,52"]
    fan_in = ["M180,16C195,16 195,34 210,34", "M180,34H210", "M180,52C195,52 195,34 210,34"]
    edges = ["M26,34H40", *fan_out, *fan_in, "M262,34H290", "M350,34H361"]
    css = ("<style>.ok{transform-box:fill-box;transform-origin:center;animation:ok 8s ease infinite both}"
           "@keyframes ok{0%,63%{transform:scale(0)}66%{transform:scale(1.25)}69%,92%{transform:scale(1);opacity:1}"
           "100%{transform:scale(1);opacity:0}}</style>")
    svg = [css, f'<g fill="none" stroke="{C.MUTED}" stroke-opacity=".7" stroke-width="1.2">']
    svg += [f'<path d="{d}"/>' for d in edges]
    svg.append(f'<path d="M320,22C320,4 236,4 236,24" stroke-dasharray="2 3" stroke-opacity=".8"/></g>')
    svg.append(mono(278, 19, "retry", 8.5, C.MUTED, anchor="middle"))
    svg.append(f'<rect x="6" y="24" width="20" height="20" fill="{C.PANEL}" stroke="{C.SUB}" stroke-width="1.3"/>'
               + mono(16, 38, "?", 11, C.TEXT, anchor="middle"))
    svg.append(box(40, 24, 52, 20, "plan", 0.7, 1.0))
    svg += [box(122, y, 58, 16, label, 1.5, 2.4, size=9.5) for y, label in ((8, "sql"), (26, "docs"), (44, "model"))]
    svg.append(box(210, 24, 52, 20, "write", 3.1, 3.6))
    svg.append(box(290, 22, 60, 24, "verify", 4.0, 4.8, stroke=a))
    svg.append(f'<g class="ok"><rect x="362" y="23" width="22" height="22" fill="{C.LIVE}"/>'
               f'<path d="M367.5,34.5L371.3,38.3L378.5,30.5" fill="none" stroke="{C.PANEL}" stroke-width="2.4"'
               ' stroke-linecap="square"/></g>')
    svg.append(pulse(edges[0], 0.3, 0.7))
    svg += [pulse(d, 0.8, 1.5) for d in fan_out]
    svg += [pulse(d, 2.4, 3.1) for d in fan_in]
    svg.append(pulse(edges[-2], 3.6, 4.0))
    svg.append(pulse(edges[-1], 4.8, 5.2))
    return "".join(svg)


def viz_heat(a, rnd):
    """Darklytics: stock-outs by product and dark store, which cluster by product."""
    cols, rows, cell, gap = 28, 4, 10, 3
    x0, y0 = 14, 16
    hot = {7, 8, 9, 20, 21}
    css = ("<style>.c{animation:c 8s ease infinite both}@keyframes c{0%{opacity:0}5%,90%{opacity:1}100%{opacity:0}}"
           "</style>")
    svg = [css, mono(14, 10, "product × dark store", 8.5, C.MUTED)]
    for c in range(cols):
        cells = []
        for r in range(rows):
            out_of_stock = rnd.random() < (0.78 if c in hot else 0.05)
            fill, opacity = (C.HOT, ".92") if out_of_stock else (a, num(rnd.uniform(0.14, 0.4)))
            cells.append(f'<rect x="{x0 + c * (cell + gap)}" y="{y0 + r * (cell + gap)}" width="{cell}" height="{cell}"'
                         f' fill="{fill}" fill-opacity="{opacity}"/>')
        svg.append(f'<g class="c" style="animation-delay:{num(c * 0.045)}s">{"".join(cells)}</g>')
    span = rows * (cell + gap) - gap
    svg.append(f'<rect x="0" y="{y0 - 3}" width="2" height="{span + 6}" fill="{C.TEXT}">'
               f'<animate attributeName="x" values="{x0 - 4};{x0 + cols * (cell + gap)};{x0 + cols * (cell + gap)}"'
               ' keyTimes="0;.16;1" dur="8s" repeatCount="indefinite"/>'
               '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.16;.17;1" dur="8s" repeatCount="indefinite"/>'
               "</rect>")
    boxes = "".join(
        f'<rect x="{x0 + lo * (cell + gap) - 3}" y="{y0 - 3}" width="{(hi - lo + 1) * (cell + gap) - gap + 6}"'
        f' height="{span + 6}" fill="none" stroke="{C.HOT}" stroke-width="1.4" stroke-dasharray="3 2"/>'
        for lo, hi in ((7, 9), (20, 21)))
    svg.append(f'<g class="fade">{boxes}{mono(386, 10, "stock-outs cluster by product", 8.5, C.HOT, anchor="end")}</g>')
    return "".join(svg)


def viz_city(a, rnd):
    """LifeLine: two districts joined by one road (a bridge), and a dispatch routed across it."""
    left = [(18, 40), (46, 18), (60, 54), (92, 32), (120, 56), (140, 22), (160, 42)]
    right = [(232, 36), (258, 16), (266, 56), (298, 30), (326, 54), (342, 20), (372, 40)]
    l_edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 5), (3, 4), (4, 6), (5, 6), (2, 4)]
    r_edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 6), (5, 6)]
    route = path_from([left[0], left[2], left[4], left[6], right[0], right[2], right[3], right[4], right[6]])
    svg = [f'<g stroke="{C.MUTED}" stroke-opacity=".55" stroke-width="1.2">']
    svg += [f'<path d="{path_from((left[i], left[j]))}"/>' for i, j in l_edges]
    svg += [f'<path d="{path_from((right[i], right[j]))}"/>' for i, j in r_edges]
    svg.append("</g>")
    svg.append(f'<path d="{path_from((left[6], right[0]))}" stroke="{C.HOT}" stroke-width="2.2" stroke-dasharray="5 3">'
               '<animate attributeName="stroke-opacity" values="1;.25;1" dur="1.2s" repeatCount="indefinite"/></path>')
    svg.append(mono(196, 30, "bridge", 8.5, C.HOT, anchor="middle"))
    svg.append(f'<path d="{route}" pathLength="1" class="draw" fill="none" stroke="{a}" stroke-width="2"'
               ' stroke-linejoin="round" style="animation-delay:.4s"/>')
    svg += [f'<circle cx="{x}" cy="{y}" r="3.2" fill="{C.PANEL}" stroke="{C.SUB}" stroke-width="1.2"/>'
            for x, y in left[1:] + right[:-1]]
    hx, hy = left[0]
    svg.append(f'<rect x="{hx - 7}" y="{hy - 7}" width="14" height="14" fill="{C.TEXT}"/>'
               f'<path d="M{hx},{hy - 4}V{hy + 4}M{hx - 4},{hy}H{hx + 4}" stroke="{C.HOT}" stroke-width="2.2"/>')
    ix, iy = right[-1]
    svg.append(f'<circle cx="{ix}" cy="{iy}" r="5" fill="{C.HOT}" opacity="0" class="ping"/>'
               f'<circle cx="{ix}" cy="{iy}" r="5" fill="{C.HOT}"/>')
    svg.append(f'<rect x="-3" y="-3" width="6" height="6" fill="{C.TEXT}" class="hold"><animateMotion dur="8s"'
               f' repeatCount="indefinite" path="{route}" keyPoints="0;0;1;1" keyTimes="0;.06;.45;1" calcMode="linear"/>'
               "</rect>")
    svg.append(mono(386, 10, "A* dispatch", 8.5, C.SUB, anchor="end"))
    return "".join(svg)


def viz_yield(a, rnd):
    """AgriFlow AI: yields climb, and a trend carries on into a forecast range."""
    vals = (0.42, 0.47, 0.45, 0.52, 0.55, 0.53, 0.6, 0.63, 0.61, 0.68, 0.7, 0.74)
    svg = [f'<path d="M0,62.5H392" stroke="{C.LINE}"/>']
    tops = []
    for i, v in enumerate(vals):
        h, x = v * 56, 12 + i * 24
        tops.append((x + 8, 62 - h))
        svg.append(f'<rect x="{x}" y="{num(62 - h)}" width="16" height="{num(h)}" fill="{a}" fill-opacity=".5"'
                   f' class="grow" style="animation-delay:{num(i * 0.06)}s"/>')
    n = len(tops)
    mx, my = sum(x for x, _ in tops) / n, sum(y for _, y in tops) / n
    slope = sum((x - mx) * (y - my) for x, y in tops) / sum((x - mx) ** 2 for x, _ in tops)

    def fit(x):
        return my + slope * (x - mx)

    x_end, x_far = tops[-1][0], 382
    svg += [
        f'<path d="M{num(tops[0][0])},{num(fit(tops[0][0]))}L{num(x_end)},{num(fit(x_end))}" pathLength="1"'
        f' class="draw" stroke="{C.TEXT}" stroke-opacity=".6" stroke-width="1.4" style="animation-delay:.6s"/>',
        f'<path d="M{num(x_end)},{num(fit(x_end))}L{x_far},{num(fit(x_far) - 14)}L{x_far},{num(fit(x_far) + 14)}Z"'
        f' fill="{a}" fill-opacity=".16" class="fade"/>',
        f'<path d="M{num(x_end)},{num(fit(x_end))}L{x_far},{num(fit(x_far))}" stroke="{a}" stroke-dasharray="3 3"'
        ' class="fade"/>',
        mono(10, 12, "yield trend + 80% range", 9, C.SUB),
    ]
    return "".join(svg)


def viz_chat(a, rnd):
    """KrishiMitra: a farmer asks in Hindi and gets an answer they can act on."""
    ask, reply = "kal barish hogi?", "70% chance of rain · hold irrigation"
    ask_w, reply_w = mono_width(ask, 10.5) + 24, mono_width(reply, 10.5) + 24
    css = (
        "<style>.u{animation:u 8s ease infinite both}"
        "@keyframes u{0%{opacity:0;transform:translateY(6px)}7%,90%{opacity:1;transform:none}100%{opacity:0}}"
        ".ty{animation:ty 8s steps(1) infinite both}@keyframes ty{0%,11%{opacity:0}12%,29%{opacity:1}30%,100%{opacity:0}}"
        ".b{animation:b 8s ease infinite both}"
        "@keyframes b{0%,29%{opacity:0;transform:translateY(6px)}35%,90%{opacity:1;transform:none}100%{opacity:0}}"
        ".dot{animation:dot .9s ease-in-out infinite}@keyframes dot{0%,100%{transform:none}40%{transform:translateY(-3px)}}"
        "</style>"
    )
    return css + "".join([
        mono(10, 16, "HI / EN", 9, C.MUTED),
        f'<g class="u"><rect x="{num(382 - ask_w)}" y="6" width="{num(ask_w)}" height="24" fill="{C.MARK}"/>'
        f'{mono(370, 22, ask, 10.5, C.MARK_INK, anchor="end")}</g>',
        f'<g class="ty" opacity="0"><rect x="10" y="36" width="46" height="24" fill="{C.RAISED}" stroke="{C.LINE}"/>'
        + "".join(f'<rect x="{22 + i * 9}" y="46" width="4" height="4" fill="{C.SUB}" class="dot"'
                  f' style="animation-delay:{i * 0.15}s"/>' for i in range(3)) + "</g>",
        f'<g class="b"><rect x="10" y="36" width="{num(reply_w)}" height="24" fill="{C.RAISED}" stroke="{C.LINE}"/>'
        f'{mono(22, 52, reply, 10.5, C.TEXT)}</g>',
    ])


def viz_cycle(a, rnd):
    """Deadlock Runtime Lab: a wait-for cycle is detected, then resolved."""
    css = (
        "<style>.pl{fill:none;stroke-width:2.4;stroke-linecap:round;stroke-dasharray:16 84;"
        "animation:pl 8s linear infinite both}"
        "@keyframes pl{0%{stroke-dashoffset:16;opacity:1}7.5%{stroke-dashoffset:-100;opacity:1}7.6%,100%{opacity:0}}"
        ".dl{animation:dl 8s ease infinite both}"
        "@keyframes dl{0%,32%{opacity:0}36%,58%{opacity:1}62%,100%{opacity:0}}"
        ".rs{animation:rs 8s ease infinite both}@keyframes rs{0%,62%{opacity:0}66%,90%{opacity:1}100%{opacity:0}}"
        "</style>"
    )

    def marker(key, colour):
        return (f'<marker id="arr-{key}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6"'
                f' orient="auto"><path d="M0,0L8,4L0,8Z" fill="{colour}"/></marker>')

    edges = ["M54,26H124", "M154,26H224", "M254,26H324", "M340,39C340,67 40,67 40,42"]
    nodes = [("P1", 40, "c"), ("R1", 140, "s"), ("P2", 240, "c"), ("R2", 340, "s")]

    def shape(kind, x, stroke, fill=None):
        fill = fill or C.PANEL
        if kind == "c":
            return f'<circle cx="{x}" cy="26" r="13" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        return f'<rect x="{x - 12}" y="14" width="24" height="24" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'

    svg = [css, "<defs>", marker("n", C.MUTED), marker("r", C.HOT), "</defs>"]
    svg += [f'<path d="{d}" fill="none" stroke="{C.MUTED}" stroke-width="1.3" marker-end="url(#arr-n)"/>' for d in edges]
    svg += [f'<path d="{d}" pathLength="100" class="pl" stroke="{a}" style="animation-delay:{num(i * 0.6)}s"/>'
            for i, d in enumerate(edges)]
    for label, x, kind in nodes:
        svg.append(shape(kind, x, a) + mono(x, 29.5, label, 10, C.TEXT, anchor="middle"))
    svg.append('<g class="dl">' + "".join(
        f'<path d="{d}" fill="none" stroke="{C.HOT}" stroke-width="1.6" marker-end="url(#arr-r)"/>' for d in edges)
        + "".join(shape(kind, x, C.HOT, fill="none") for _, x, kind in nodes)
        + mono(190, 52, "cycle detected", 9, C.HOT, anchor="middle") + "</g>")
    svg.append('<g class="rs">' + shape("c", 240, C.MUTED) + mono(240, 29.5, "P2", 10, C.MUTED, anchor="middle")
               + f'<path d="M234,20L246,32M246,20L234,32" stroke="{C.HOT}" stroke-width="1.5"/>'
               + mono(190, 52, "P2 terminated · resolved", 9, C.LIVE, anchor="middle") + "</g>")
    return "".join(svg)


def viz_voice(a, rnd):
    """Echo Voice Studio: a spoken reminder is transcribed and becomes a task."""
    said, task, size = "remind me to call mom at 6 pm", "task · call mom · 6:00 pm", 9.5
    cw = size * MONO_W
    T, t0, per = 8.0, 0.5, 0.06
    css = ("<style>.wv{transform-box:fill-box;transform-origin:center;animation:wv .9s ease-in-out infinite alternate}"
           "@keyframes wv{from{transform:scaleY(.25)}to{transform:none}}"
           ".tk{transform-box:fill-box;transform-origin:left center;animation:tk 8s ease infinite both}"
           "@keyframes tk{0%,32%{opacity:0;transform:scale(.7)}36%{opacity:1;transform:scale(1.05)}"
           "39%,88%{opacity:1;transform:none}100%{opacity:0}}</style>")
    svg = [css]
    for i in range(18):
        h = rnd.uniform(10, 40) * (0.5 + 0.5 * math.sin(math.pi * (i + 0.5) / 18))
        svg.append(f'<rect x="{16 + i * 7}" y="{num(34 - h / 2)}" width="3.6" height="{num(h)}" fill="{a}"'
                   f' fill-opacity=".85" class="wv" style="animation-delay:{num(-rnd.uniform(0, 0.9))}s"/>')
    svg.append(f'<path d="M150,34H170M165,29.5L170.5,34L165,38.5" fill="none" stroke="{C.MUTED}" stroke-width="1.4"'
               ' stroke-linecap="square"/>')
    frames = [(0, 0)] + [(t0 + k * per, num((k + 1) * cw + 1)) for k in range(len(said))] + [(7.4, 0)]
    loop = ' repeatCount="indefinite"'
    svg.append(f'<clipPath id="said-clip"><rect x="181" y="14" width="{num(len(said) * cw + 1)}" height="17">'
               f'{discrete("width", frames, T, extra=loop)}'
               f'</rect></clipPath><g clip-path="url(#said-clip)">{mono(182, 26, said, size, C.TEXT)}</g>')
    w = 30 + mono_width(task, size) + 12
    assert 182 + w < 392, "the task pill overflows the band"
    svg.append(f'<g class="tk"><rect x="182" y="36" width="{num(w)}" height="22" fill="{C.MARK}"/>'
               f'<path d="M193,47.2L196,50.2L201.5,44.2" fill="none" stroke="{C.MARK_INK}" stroke-width="1.6"'
               ' stroke-linecap="square"/>'
               f'{mono(208, 50.5, task, size, C.MARK_INK)}</g>')
    return "".join(svg)


VIZ = {"fan": viz_fan, "route": viz_route, "ring": viz_ring, "agents": viz_agents, "heat": viz_heat, "city": viz_city,
       "yield": viz_yield, "chat": viz_chat, "cycle": viz_cycle, "voice": viz_voice}


def card(p: dict, seed: int) -> str:
    W, H = 440, 258
    a = C.ACCENT
    defs, back, border = frame(W, H, "card")
    defs += '<clipPath id="band"><rect width="392" height="68"/></clipPath>'
    band_css, band = sheen(W, H, delay=2 + seed * 1.7, period=18)
    out = [back, f'<g clip-path="url(#card-clip)">{band}<g class="rise" style="animation-delay:{num(.1 + (seed % 2) * .12)}s">',
           kicker(24, 36, p["label"], 9.5, C.MUTED),
           display(24, 72, p["title"], 25, C.TEXT, weight=700)]

    if p.get("team"):
        status = f"team of {len(p['team'])}"
        out.append(mono(W - 24, 36, status, 10.5, C.MUTED, anchor="end"))
        left = W - 24 - mono_width(status, 10.5)
    else:
        kw = kicker_width("Live", 9.5)
        out.append(square(W - 24 - kw - 9, 32.5, 6, fill=C.LIVE, opacity="0", **{"class": "ping"})
                   + square(W - 24 - kw - 9, 32.5, 6, fill=C.LIVE) + kicker(W - 24, 36, "Live", 9.5, C.SUB, anchor="end"))
        left = W - 24 - kw - 14
    assert 24 + kicker_width(p["label"], 9.5) < left - 12, p["slug"]
    assert 24 + display_width(p["title"], 25, weight=700) < W - 24, p["slug"]

    viz = VIZ[p["viz"]](a, random.Random(seed))
    out.append(f'<g transform="translate(24,90)"><g clip-path="url(#band)">{viz}</g></g>')

    lines = wrap(p["blurb"], 13.5, 392)
    assert len(lines) <= 2, f"{p['slug']}: blurb wraps to {len(lines)} lines"
    out += [sans(24, 186 + i * 20, line, 13.5, C.SUB) for i, line in enumerate(lines)]
    tags = "  ·  ".join(p["tags"])
    assert mono_width(tags, 11) < W - 48, f"{p['slug']}: tags overflow"
    out.append(mono(24, 236, tags, 11, C.MUTED))
    out.append("</g></g>" + border)
    label = f"{p['title']} ({p['label'].lower()}): {p['blurb']} Built with {', '.join(p['tags'])}."
    return document(W, H, "".join(out), label=label, css=RISE + CARD_CSS + band_css, defs=defs)


def statement_lines(runs, size, widths):
    """Wrap (text, highlighted) runs into lines; widths[i] is line i's measure (the last one repeats).

    Returns each line as (text, highlighted) segments. A space is highlighted only between two highlighted words.
    """
    words, word = [], []
    for text, lit in runs:
        for ch in text:
            if ch == " ":
                if word:
                    words.append(word)
                    word = []
                continue
            if word and word[-1][1] == lit:
                word[-1] = (word[-1][0] + ch, lit)
            else:
                word.append((ch, lit))
    if word:
        words.append(word)

    def width(pieces):
        return sum(text_width(t, size, weight=600 if lit else 400) for t, lit in pieces)

    space = text_width(" ", size)
    lines, line, used = [], [], 0.0
    for wd in words:
        measure = widths[min(len(lines), len(widths) - 1)]
        w = width(wd)
        if line and used + space + w > measure:
            lines.append(line)
            line, used = [], 0.0
        used += (space if line else 0) + w
        line.append(wd)
    lines.append(line)

    out = []
    for line in lines:
        segs = []
        for k, wd in enumerate(line):
            if k:
                segs.append((" ", line[k - 1][-1][1] and wd[0][1]))
            segs.extend(wd)
        merged = []
        for t, lit in segs:
            if merged and merged[-1][1] == lit:
                merged[-1] = (merged[-1][0] + t, lit)
            else:
                merged.append((t, lit))
        out.append(merged)
    return out



# ── about: a plain column of my own words, and a short fact sheet ──────────
def about_card() -> str:
    W = 1200
    size, pitch, x0, measure, y0 = 21, 34, 64, 600, 92
    lines = statement_lines(STATEMENT, size, [measure])
    assert len(lines) <= 6, f"the statement runs to {len(lines)} lines"
    out = [f'<g class="rise">{kicker(x0, 52, "About · in my own words", 10.5, C.MUTED)}</g>']
    for i, segs in enumerate(lines):
        spans, width = [], 0.0
        for text, lit in segs:
            width += text_width(text, size, weight=600 if lit else 400)
            spans.append(f'<tspan font-weight="600" fill="{C.TEXT}">{esc(text)}</tspan>' if lit else esc(text))
        assert width <= measure + 1, f"statement line {i + 1} overflows"
        out.append(f'<g class="rise" style="animation-delay:{num(0.2 + i * 0.1)}s">'
                   f'<text x="{x0}" y="{y0 + i * pitch}" font-family="{SANS}" font-size="{size}" fill="{C.SUB}"'
                   f' xml:space="preserve">{"".join(spans)}</text></g>')
    sign_y = y0 + (len(lines) - 1) * pitch + 46  # the closing line; the signature sits 42 below it
    sign_at = len(out)

    rx, y = 760, 52
    for i, (label, value, aside) in enumerate(PROFILE):
        assert text_width(value, 14.5) < W - 48 - rx, label
        row = kicker(rx, y, label, 9.5, C.MUTED) + sans(rx, y + 24, value, 14.5, C.TEXT)
        bottom = y + 24
        if aside:
            row += sans(rx, bottom + 20, aside, 13.5, C.MUTED)
            bottom += 20
        out.append(f'<g class="rise" style="animation-delay:{num(0.3 + i * 0.1)}s">{row}</g>')
        y = bottom + 40
    right_bottom = y - 40
    sign_y = max(sign_y, right_bottom - 42)  # sign off level with the last profile row
    out[sign_at:sign_at] = [
        f'<g class="rise" style="animation-delay:.9s">{sans(x0, sign_y, CLOSING, 16, C.MUTED)}</g>',
        f'<g class="rise" style="animation-delay:1.1s">{display(x0, sign_y + 42, "— Deepak", 22, C.TEXT, weight=700)}</g>',
    ]
    H = max(sign_y + 42, right_bottom) + 44
    out.insert(0, f'<rect x="712" y="36" width="1" height="{H - 72}" fill="{C.LINE}"/>')
    defs, back, border = frame(W, H, "about")
    band_css, band = sheen(W, H, delay=4, period=20)
    body = back + '<g clip-path="url(#about-clip)">' + band + "".join(out) + "</g>" + border
    statement = "".join(t for t, _ in STATEMENT)
    facts = "; ".join(f"{k}: {v}{' ' + a if a else ''}" for k, v, a in PROFILE)
    return document(W, H, body, label=f"About: {statement} {CLOSING} {facts}.", css=RISE + band_css, defs=defs)


# ── wins: the headline result, then the rest of the podium ─────────────────
def wins_card() -> str:
    W, H = 1200, 300
    defs, back, border = frame(W, H, "wins")
    band_css, band = sheen(W, H, delay=5, period=20)
    x0 = 64
    out = [back, '<g clip-path="url(#wins-clip)">', band,
           f'<g class="rise">{kicker(x0, 52, "TransOrg AgentIQ Datathon · Sep 2026", 10.5, C.MUTED)}</g>']
    one_w = display_width("#1", 76)
    out.append(f'<g class="rise" style="animation-delay:.15s">{display(x0, 132, "#1", 76, C.TEXT)}</g>')
    bx = x0 + one_w + 22
    out.append(highlight(bx, 128, display_width("Best Pipeline", 34, weight=700), 34, delay=1.0))
    out.append(f'<g class="rise" style="animation-delay:.3s">{display(bx, 128, "Best Pipeline", 34, C.TEXT, weight=700)}</g>')
    story = ("With the UPI Risk Desk team: a five-agent LLM risk desk on a graph-analytics fraud pipeline "
             "that found 121 dispute rings in 20K UPI payments.")
    lines = wrap(story, 15, 560)
    assert len(lines) <= 3, "the win's story is too long"
    out += [f'<g class="rise" style="animation-delay:{num(0.4 + i * 0.08)}s">{sans(x0, 172 + i * 22, line, 15, C.SUB)}</g>'
            for i, line in enumerate(lines)]

    out.append(f'<rect x="688" y="36" width="1" height="170" fill="{C.LINE}"/>')
    for i, (badge, title, detail) in enumerate(WINS):
        y = 58 + i * 58
        out.append(f'<g class="rise" style="animation-delay:{num(0.45 + i * 0.1)}s">'
                   + display(724, y + 6, badge, 17, C.TEXT, weight=700)
                   + sans(818, y, title, 16, C.TEXT, weight=600) + mono(818, y + 20, detail, 11, C.MUTED) + "</g>")
        assert 818 + mono_width(detail, 11) < W - 40, title

    out.append(f'<rect x="{x0}" y="234" width="{W - 2 * x0}" height="1" fill="{C.LINE}" class="swipe"'
               ' style="animation-delay:.5s"/>')
    certs = "  ·  ".join(CERTIFICATES)
    out.append(f'<g class="rise" style="animation-delay:.7s">{display(x0, 272, "Certified 8 times", 18, C.TEXT, weight=700)}'
               + mono(x0 + display_width("Certified 8 times", 18, weight=700) + 24, 271, certs, 12, C.MUTED) + "</g>")
    out.append("</g>" + border)
    label = ("Wins: #1 Best Pipeline at the TransOrg AgentIQ Datathon, September 2026, with the UPI Risk Desk team; "
             + "; ".join(f"{b} {t}, {d}" for b, t, d in WINS)
             + ". Certified 8 times: " + ", ".join(CERTIFICATES) + ".")
    return document(W, H, "".join(out), label=label, css=RISE + band_css, defs=defs)


# ── the toolkit, as a turning 3D map ───────────────────────────────────────
def used_in(skill: str) -> list[str]:
    """The projects whose cards list this skill among their tags."""
    return [p["title"] for p in PROJECTS + EARLIER
            if any(t == skill or t.startswith(skill + " ") for t in p["tags"])]


W_LAT, H_LAT = 1200, 500
P_LAT, K_LAT = 42.0, 0.4    # seconds per turn; the sine of the camera's downward tilt
CX, CY, RC, FLOOR = 392, 232, 222, 122
PLANES = [-30, 26, -8, 46, -38, 12, 38]
LEAD, WIN = 2.6, 4.6        # the first lock-on peaks 2.6 s in; each lasts 4.6 s
G_LAT = P_LAT - LEAD        # how far into its turn the map starts, so cluster 0 arrives in front at LEAD


def depth_scale(d):
    return 0.925 + 0.175 * d  # matches the dp keyframes: 1.1 in front, .75 at the back


def label_box(kind, label, sx, sy, s):
    if kind == "hub":
        half = max(mono_width(label, 9.5) / 2 + 3, 10)  # the node and its tag above, as one box
        return sx - half * s, sy - 27 * s, sx + half * s, sy + 10 * s
    tw = text_width(label, 12.5, weight=600 if kind == "lock" else 500)
    return sx - 6 * s, sy - 12 * s, sx + (10 + tw) * s, sy + 7 * s


def overlap(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def place(seed):
    """Lay out every cluster: the featured skill on its schedule angle, the hub beside it, the rest around."""
    rnd = random.Random(seed)
    n = len(CLUSTERS)
    layout = []
    for c, (cname, tag, skills, lock) in enumerate(CLUSTERS):
        assert lock in skills, f"{cname}: {lock} is not one of its skills"
        phi = math.radians(90 - c * 360 / n)
        tu, tv = RC * math.cos(phi), RC * math.sin(phi)
        # Seen face-on, depth is squashed, so the hub sits beside the featured skill along the turn.
        cu, cv = tu - 84 * math.sin(phi) - 22 * math.cos(phi), tv + 84 * math.cos(phi) - 22 * math.sin(phi)
        turn = math.pi / 2 - phi

        def face_on(points):
            boxes = []
            for kind, label, (u, v) in points:
                sx = u * math.cos(turn) - v * math.sin(turn)
                sy = K_LAT * (u * math.sin(turn) + v * math.cos(turn))
                boxes.append(label_box(kind, label, sx, sy, 1.1))
            return all(overlap(a, b) == 0 for i, a in enumerate(boxes) for b in boxes[i + 1:])

        for _ in range(300):
            placed = [("hub", tag, (cu, cv)), ("lock", lock, (tu, tv))]
            for skill in (s for s in skills if s != lock):
                for _ in range(400):
                    ang, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(38, 92)
                    q = (cu + r * math.cos(ang), cv + r * math.sin(ang))
                    trial = placed + [("skill", skill, q)]
                    if all(math.dist(q, p[2]) >= 42 for p in placed) and 110 < math.hypot(*q) < 300 and face_on(trial):
                        placed = trial
                        break
                else:
                    break
            if len(placed) == len(skills) + 1:
                break
        else:
            return None
        layout.append(placed)
    return layout


def crowding(layout):
    """How much the labels in the front half overlap, summed over one turn."""
    score = 0.0
    for k in range(36):
        turned = math.radians(360 * (k * P_LAT / 36 + G_LAT) / P_LAT)
        boxes = []
        for c, placed in enumerate(layout):
            for kind, label, (u, v) in placed:
                a = math.atan2(v, u) + turned
                d = math.sin(a)
                if d < -0.3:
                    continue
                r = math.hypot(u, v)
                sx, sy = CX + r * math.cos(a), CY + PLANES[c] + K_LAT * r * math.sin(a)
                boxes.append((label_box(kind, label, sx, sy, depth_scale(d)), (d + 1) / 2))
        score += sum(overlap(a, b) * wa * wb for i, (a, wa) in enumerate(boxes) for b, wb in boxes[i + 1:])
    return score


_LAYOUT = None


def layout_map():
    """The least crowded of 40 seeded layouts (worked out once; both editions share it)."""
    global _LAYOUT
    if _LAYOUT is None:
        options = [lay for lay in (place(seed) for seed in range(40)) if lay]
        assert options, "no layout keeps each cluster's labels apart"
        _LAYOUT = min(options, key=crowding)
    return _LAYOUT


def latent() -> str:
    """Skills as points on a slowly turning 3D map, one cluster per kind of work.

    Each cluster sits on its own horizontal plane. A plane is drawn squashed
    (scale 1, K) and spun by CSS; each point then un-spins and un-squashes, so
    its label stays upright while the point traces the ellipse a real 3D turn
    would. Depth is shown by size and fade. A lock-on visits one skill per
    cluster as it swings to the front, and the readout says where it ships.
    """
    W, H, P, K = W_LAT, H_LAT, P_LAT, K_LAT
    n = len(CLUSTERS)
    builds = len(PROJECTS + EARLIER)
    PX, PW, top = 812, 348, 66
    PY, PH = top + 82, 186
    w = WIN / P * 100
    layout = layout_map()

    def pc(f):
        return num(w * f)

    def front_delay(phi):
        """CSS delay that peaks the depth animation when a point at planar angle `phi` swings to the front."""
        t = ((90 - phi) / 360 * P - G_LAT) % P
        return t - P if t > 1e-6 else 0.0

    defs, back, border = frame(W, H, "lat")
    css = RISE + (
        f".orb,.unorb{{animation:orb {num(P)}s linear -{num(G_LAT)}s infinite}}.unorb{{animation-name:unorb}}"
        "@keyframes orb{to{transform:rotate(360deg)}}@keyframes unorb{to{transform:rotate(-360deg)}}"
        f".dp{{animation:dp {num(P)}s ease-in-out infinite}}"
        "@keyframes dp{0%,100%{transform:scale(1.1);opacity:1}50%{transform:scale(.75);opacity:.35}}"
        ".sweep{animation:orb 10s linear infinite}"
        f".lk,.ro,.lkp{{opacity:0;animation:ro {num(P)}s linear infinite}}.lk{{animation-name:lk}}"
        ".lkp{animation-name:lkp}.first{opacity:1}"
        f"@keyframes ro{{0%{{opacity:0;transform:translateX(12px)}}{pc(.12)}%,{pc(.88)}%{{opacity:1;transform:none}}"
        f"{pc(1)}%,100%{{opacity:0;transform:none}}}}"
        f"@keyframes lk{{0%{{opacity:0;transform:scale(2.2) rotate(-45deg)}}{pc(.1)}%{{opacity:1}}"
        f"{pc(.22)}%,{pc(.9)}%{{opacity:1;transform:none}}{pc(1)}%,100%{{opacity:0;transform:scale(.6)}}}}"
        f"@keyframes lkp{{0%{{opacity:.8;transform:scale(.5)}}{pc(.32)}%,100%{{opacity:0;transform:scale(3)}}}}"
    )
    fy = CY + FLOOR
    floor_r = 270
    band_css, band = sheen(W, H, delay=7, period=24)
    css += band_css
    out = [back, '<g clip-path="url(#lat-clip)">', band,
           kicker(44, 40, "~/toolkit · 3D view", 10.5, C.MUTED),
           mono(44, H - 22, "a hand-placed map of my stack, grouped by purpose", 11, C.MUTED)]

    # The floor: rings, turning spokes and a slow sweep, with a stem up to the centre.
    squash = f"scale(1,{num(K)})"
    out.append("".join(f'<ellipse cx="{CX}" cy="{fy}" rx="{r}" ry="{num(K * r)}" fill="none" stroke="{C.LINE}"/>'
                       for r in (90, 180, floor_r)))
    spokes = "".join(f'M{num(22 * math.cos(math.radians(a)))},{num(22 * math.sin(math.radians(a)))}'
                     f'L{num(floor_r * math.cos(math.radians(a)))},{num(floor_r * math.sin(math.radians(a)))}'
                     for a in range(0, 360, 30))
    sweep_end = (floor_r * math.cos(math.radians(36)), floor_r * math.sin(math.radians(36)))
    out.append(f'<g transform="translate({CX},{fy}) {squash}"><g class="orb">'
               f'<path d="{spokes}" stroke="{C.LINE}" vector-effect="non-scaling-stroke"/></g>'
               f'<g class="sweep"><path d="M0,0L{floor_r},0A{floor_r},{floor_r} 0 0 1 {num(sweep_end[0])},'
               f'{num(sweep_end[1])}Z" fill="{C.ACCENT}" fill-opacity=".06"/>'
               f'<path d="M0,0L{num(sweep_end[0])},{num(sweep_end[1])}" stroke="{C.ACCENT}" stroke-opacity=".5"'
               ' vector-effect="non-scaling-stroke"/></g></g>')
    out.append(f'<path d="M{CX},{fy}V{CY}" stroke="{C.MID}" stroke-dasharray="2 4"/>'
               + square(CX, CY, 16, fill="none", stroke=C.ACCENT, stroke_opacity=".55")
               + square(CX, CY, 6, fill=C.ACCENT))

    readouts, legend, leaders = [], [], []
    for c, ((cname, tag, skills, lock), placed) in enumerate(zip(CLUSTERS, layout)):
        hue = C.SERIES[c]
        yc = CY + PLANES[c]
        cu, cv = placed[0][2]
        lines = "".join(f"M{num(cu)},{num(cv)}L{num(u)},{num(v)}" for kind, _, (u, v) in placed if kind != "hub")
        plane = [f'<g transform="translate({CX},{yc}) {squash}"><g class="orb">',
                 f'<circle r="{RC}" fill="none" stroke="{hue}" stroke-opacity=".18" stroke-dasharray="2 9"'
                 ' vector-effect="non-scaling-stroke"/>',
                 f'<path d="{lines}" stroke="{hue}" stroke-opacity=".5" vector-effect="non-scaling-stroke"/>']
        lead_t = LEAD + c * P / n
        start = lead_t - WIN / 2
        first = " first" if c == 0 else ""
        for kind, label, (u, v) in placed:
            inner = ""
            if kind == "hub":
                drop = FLOOR - PLANES[c]
                inner = (f'<path d="M0,10V{drop}" stroke="{hue}" stroke-opacity=".4" stroke-dasharray="2 4"/>'
                         f'<ellipse cx="0" cy="{drop}" rx="6" ry="2.2" fill="{hue}" fill-opacity=".55"/>')
                body = (square(0, 0, 15, fill=C.PANEL, stroke=hue, stroke_width="1.6") + square(0, 0, 6, fill=hue)
                        + mono(0, -15, label, 9.5, C.SUB, anchor="middle", weight=700, track=1))
            else:
                body = (f'<circle r="5.5" fill="{C.PANEL}"/><circle r="3.6" fill="{hue}"/>'
                        + sans(9, 4.3, label, 12.5, C.TEXT, weight=600 if kind == "lock" else 500))
                if kind == "lock":
                    body += (f'<g class="lk{first}" style="animation-delay:{num(start - P)}s">'
                             f'<path d="M-13,-6V-13H-6M6,-13H13V-6M13,6V13H6M-6,13H-13V6" fill="none" stroke="{C.TEXT}"'
                             ' stroke-width="1.5" stroke-linecap="square"/></g>'
                             + square(0, 0, 16, fill="none", stroke=hue, stroke_width="1.4", **{"class": "lkp"},
                                      style=f"animation-delay:{num(start - P)}s"))
            phi_p = math.degrees(math.atan2(v, u))
            plane.append(f'<g transform="translate({num(u)},{num(v)})"><g class="unorb">'
                         f'<g transform="scale(1,{num(1 / K)})">{inner}'
                         f'<g class="dp" style="animation-delay:{num(front_delay(phi_p))}s">{body}</g></g></g></g>')
        plane.append("</g></g>")
        out.append("".join(plane))

        # A leader line from the locked point to the readout, following the point while it swings past.
        times = [start + WIN * i / 10 for i in range(11)]
        pos = [(CX + RC * math.cos(math.radians(90 + 360 * (t - lead_t) / P)),
                yc + K * RC * math.sin(math.radians(90 + 360 * (t - lead_t) / P))) for t in times]
        key = "0;" + ";".join(f"{t / P:.4f}" for t in times) + ";1"
        xs = ";".join(num(x) for x in [pos[0][0], *(x for x, _ in pos), pos[-1][0]])
        ys = ";".join(num(y) for y in [pos[0][1], *(y for _, y in pos), pos[-1][1]])
        assert 0 < start and start + WIN < P, "a lock-on window wraps round the turn"
        leaders.append(f'<line x1="{num(pos[0][0])}" y1="{num(pos[0][1])}" x2="{PX}" y2="{PY + 72}" stroke="{hue}"'
                       f' stroke-opacity=".75" stroke-dasharray="3 4" class="ro" style="animation-delay:{num(start - P)}s">'
                       f'<animate attributeName="x1" values="{xs}" keyTimes="{key}" dur="{num(P)}s" repeatCount="indefinite"/>'
                       f'<animate attributeName="y1" values="{ys}" keyTimes="{key}" dur="{num(P)}s" repeatCount="indefinite"/>'
                       "</line>")

        # The readout for this lock-on.
        projects = used_in(lock)
        assert projects, f"no project card lists {lock}"
        names = wrap(" · ".join(projects), 13, PW - 48)
        assert len(names) <= 2 and display_width(lock, 30) < PW - 48, lock
        lit = len(projects)
        cell = (PW - 48 - 4 * (builds - 1)) / builds
        bar = "".join(f'<rect x="{num(PX + 24 + i * (cell + 4))}" y="{PY + 118}" width="{num(cell)}" height="6"'
                      f' fill="{hue if i < lit else C.LINE}"/>' for i in range(builds))
        count = f"in {lit} of {builds} builds"
        assert 14 + kicker_width(cname, 10) + mono_width(count, 10.5) < PW - 60, cname
        readouts.append(
            f'<g class="ro{first}" style="animation-delay:{num(start - P)}s">'
            + display(PX + 24, PY + 82, lock, 30, C.TEXT)
            + square(PX + 28, PY + 102, 8, fill=hue)
            + kicker(PX + 38, PY + 106, cname, 10, C.SUB)
            + mono(PX + PW - 24, PY + 106, count, 10.5, C.MUTED, anchor="end")
            + bar + "".join(sans(PX + 24, PY + 146 + i * 18, line, 13, C.SUB) for i, line in enumerate(names)) + "</g>")

        # Its legend entry, which lights up while the cluster is locked.
        col, row = divmod(c, 4)
        lx, ly = PX + col * 178, PY + PH + 32 + row * 26
        legend.append(f'<rect x="{lx - 8}" y="{ly - 17}" width="170" height="24" fill="{hue}" fill-opacity=".14"'
                      f' stroke="{hue}" class="ro{first}" style="animation-delay:{num(start - P)}s"/>'
                      + square(lx + 4, ly - 5, 8, fill=hue)
                      + sans(lx + 16, ly, cname, 13, C.TEXT)
                      + mono(lx + 156, ly, str(len(skills)), 11, C.MUTED, anchor="end"))
        assert text_width(cname, 13) < 128, cname

    # The panel on the right.
    total_skills = sum(len(skills) for _, _, skills, _ in CLUSTERS)
    blurb = "Skills grouped by what they do, turning in 3D."
    assert text_width(blurb, 14) < PW, "the map panel's line is too long"
    out += leaders
    out += [kicker(PX, top, f"Skill map · {n} clusters · {total_skills} skills", 10, C.MUTED),
            display(PX, top + 38, "My stack, mapped", 30, C.TEXT),
            sans(PX, top + 62, blurb, 14, C.SUB),
            f'<rect x="{PX + .5}" y="{PY + .5}" width="{PW - 1}" height="{PH - 1}" fill="{C.INSET}" stroke="{C.LINE}"/>',
            f'<path d="M{PX + 6},{PY + 20}V{PY + 6}H{PX + 20}M{PX + PW - 20},{PY + 6}H{PX + PW - 6}V{PY + 20}'
            f'M{PX + PW - 6},{PY + PH - 20}V{PY + PH - 6}H{PX + PW - 20}M{PX + 20},{PY + PH - 6}H{PX + 6}V{PY + PH - 20}"'
            f' fill="none" stroke="{C.MUTED}" stroke-width="1.5" stroke-linecap="square"/>',
            f'<path transform="translate({PX + 30},{PY + 24})" d="M-6,-2.5V-6H-2.5M2.5,-6H6V-2.5M6,2.5V6H2.5M-2.5,6H-6V2.5"'
            f' fill="none" stroke="{C.TEXT}" stroke-width="1.4" stroke-linecap="square"/>',
            square(PX + 30, PY + 24, 3, fill=C.TEXT),
            kicker(PX + 44, PY + 28, "Target lock", 10, C.MUTED),
            square(PX + PW - 26, PY + 24, 7, fill=C.MARK, **{"class": "blink"}),
            f'<rect x="{PX + 20}" y="{PY + 44}" width="{PW - 40}" height="1" fill="{C.LINE}"/>']
    out += readouts + legend
    out.append("</g>" + border)
    label = ("Skill map: my toolkit as a slowly turning 3D map of seven clusters. "
             + " ".join(f"{name}: {', '.join(skills)}." for name, _, skills, _ in CLUSTERS)
             + " A lock-on visits one skill per cluster and shows where it ships: "
             + "; ".join(f"{lock} in {', '.join(used_in(lock))}" for *_, lock in CLUSTERS) + ".")
    return document(W, H, "".join(out), label=label, css=css, defs=defs)


# ── connect buttons ────────────────────────────────────────────────────────
def button(i: int, icon: str, title: str, sub: str) -> str:
    W, H = 560, 84
    defs, back, border = frame(W, H, "btn")
    band_css, band = sheen(W, H, delay=3 + i * 1.1, period=12)
    css = RISE + band_css + (
        ".nudge{animation:nudge 3s ease-in-out infinite}"
        "@keyframes nudge{0%,60%,100%{transform:none}30%{transform:translate(2px,-2px)}}"
    )
    out = (
        back + f'<g clip-path="url(#btn-clip)">{band}<g class="rise" style="animation-delay:{num(.1 + i * .08)}s">'
        + f'<path transform="translate(44,42) scale(1.05)" d="{icon_path(icon)}" fill="none" stroke="{C.TEXT}"'
          ' stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        + sans(84, 38, title, 18, C.TEXT, weight=600) + mono(84, 60, sub, 12, C.MUTED)
        + f'<g class="nudge"><path transform="translate({W - 36},42)" d="M-5,5L5,-5M-2.5,-5H5V2.5" fill="none"'
          f' stroke="{C.SUB}" stroke-width="1.6" stroke-linecap="square"/></g>'
        + "</g></g>" + border
    )
    return document(W, H, out, label=f"{title}: {sub}", css=css, defs=defs)


# ── footer: the satin again, and a few closing lines ───────────────────────
def footer() -> str:
    W, H = 1200, 180
    defs, _, _ = frame(W, H, "foot")
    css, cloth = satin("footer", W, H, phase=20)
    band_css, band = sheen(W, H, delay=6, period=22, strength=1.2)
    per = 4.0
    total = per * len(CLOSERS)
    css += band_css + (
        f".say{{animation:say {num(total)}s ease infinite both}}"
        f"@keyframes say{{0%{{opacity:0;transform:translateY(6px)}}{num(.6 / total * 100)}%,"
        f"{num((per - .6) / total * 100)}%{{opacity:1;transform:none}}{num(per / total * 100)}%,100%{{opacity:0}}}}"
    )
    says = []
    for i, line in enumerate(CLOSERS):
        assert display_width(line, 30, weight=700) < W - 160, "a closing line is too wide"
        says.append(f'<g class="say" style="animation-delay:{num(i * per)}s" opacity="{1 if i == 0 else 0}">'
                    f'{display(W / 2, 92, line, 30, C.TEXT, anchor="middle", weight=700)}</g>')
    out = (
        f'<rect width="{W}" height="{H}" fill="{SATIN_BASE}"/><g clip-path="url(#foot-clip)">{cloth}{band}'
        + "".join(says)
        + mono(W / 2, 140, "thanks for stopping by  ·  github.com/Deepak17kb", 11.5, C.MUTED, anchor="middle")
        + "</g>"
    )
    label = "Thanks for stopping by. " + " ".join(CLOSERS) + " The black satin flows behind the words."
    return document(W, H, out, label=label, css=css, defs=defs)


def render() -> dict[str, str]:
    """Every image, in the current edition."""
    files = {"hero.svg": hero(), "about.svg": about_card(), "wins.svg": wins_card(), "latent.svg": latent(),
             "footer.svg": footer()}
    files |= {f"sections/{slug}.svg": section(n, i, title) for n, (slug, i, title) in enumerate(SECTIONS)}
    files |= {f"projects/{p['slug']}.svg": card(p, seed) for seed, p in enumerate(PROJECTS + EARLIER)}
    files |= {f"connect/{slug}.svg": button(i, icon, title, sub) for i, (slug, icon, title, sub) in enumerate(LINKS)}
    return files


def main() -> None:
    written = set()
    for edition in EDITIONS:
        use(edition)
        for name, svg in render().items():
            path = ASSETS / edition / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(svg, encoding="utf-8", newline="\n")
            written.add(path)
            print(f"{edition}/{name:32} {len(svg.encode()) / 1024:6.1f} KB")
    # Drop images this script no longer draws, so the folder matches the README.
    for stale in sorted(set(ASSETS.rglob("*.svg")) - written):
        stale.unlink()
        print(f"removed {stale.relative_to(ASSETS)}")
    for folder in sorted((p for p in ASSETS.rglob("*") if p.is_dir()), reverse=True):
        if not any(folder.iterdir()):
            folder.rmdir()


if __name__ == "__main__":
    main()
