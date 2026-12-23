"""Palette, fonts and SVG helpers shared by the profile README generators.

The theme is the portfolio's black silk: satin black, ice-white type, one pale
sheen for accents, serif headlines and hairline rules. The hero and footer hang
on the satin itself (see silk.py), and a slow band of light sweeps across every
panel now and then, as it does across the portfolio's satin. Satin is black
whatever GitHub's theme, so there is one edition, drawn under assets/silk/.

Colours are solid: no gradients, no glows. (The satin is an embedded photo, and
the band of light is a stack of faint strips.)

Every SVG is self-contained: GitHub serves README images through a sandboxed
proxy, so nothing may load from outside. The three typefaces (modified Source
fonts, see fonts/README.md) are embedded as base64 WOFF2. With fontTools
installed (`pip install fonttools brotli`) each image carries only the glyphs it
draws; without it the whole font is embedded, which still works, only bigger.
"""

from __future__ import annotations

import base64
import html
import io
import re
from functools import lru_cache
from pathlib import Path
from textwrap import wrap as _wrap
from types import SimpleNamespace
from xml.sax.saxutils import escape

try:
    from fontTools import subset as _subset
    from fontTools.ttLib import TTFont
except ImportError:  # embed whole fonts and estimate text widths instead
    _subset = TTFont = None

FONT_DIR = Path(__file__).resolve().parent / "fonts"

# ── the palette: black silk ──
EDITIONS = {
    "silk": dict(
        BG="#07080B", PANEL="#0B0C10", INSET="#12141A", RAISED="#1A1D25",  # satin blacks, a little cool
        LINE="#232631", MID="#353A47",  # hairlines and card borders; a step lighter for guides
        TEXT="#ECEFF6", SUB="#B3BACB", MUTED="#7C8396",  # ice white, and two quieter greys
        ACCENT="#B9C7EE",  # the satin's sheen: lines, signals and section numbers
        MARK="#DCE3F5", MARK_INK="#0B0C10",  # a pale fill, and ink on it
        HILITE="#9DB0E6",  # the underline under a marked phrase
        HOT="#F07178", LIVE="#4FD69C",  # anomalies; live signals
        # Categorical, always in this order. Checked with the dataviz palette validator on PANEL: all checks pass.
        SERIES=("#338CED", "#E76624", "#00A888", "#D28E05", "#E24D8B", "#0AAC23", "#9887EF"),
    ),
}
C = SimpleNamespace()


def use(edition: str = "silk") -> None:
    """Switch every colour in C to one edition."""
    C.__dict__.clear()
    C.__dict__.update(EDITIONS[edition], NAME=edition)


use()

SERIF = "'Ledger Serif',Georgia,'Times New Roman',serif"
SANS = "'Ledger Sans','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
MONO = "'Ledger Mono',Consolas,'SF Mono',Menlo,monospace"
MONO_W = 0.6  # Source Code Pro's advance, in em

# family: (file, the weights it covers)
FONTS = {
    "Ledger Serif": ("ledger-serif-latin.woff2", "600 900"),
    "Ledger Sans": ("ledger-sans-latin.woff2", "400 700"),
    "Ledger Mono": ("ledger-mono-latin.woff2", "400 700"),
}

BASE_CSS = (
    "text{font-kerning:normal;font-variant-numeric:tabular-nums lining-nums}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def esc(text: str) -> str:
    return escape(text, {'"': "&quot;"})


def num(value: float) -> str:
    """Compact number for SVG attributes."""
    return f"{value:.2f}".rstrip("0").rstrip(".")


# ── fonts ──────────────────────────────────────────────────────────────────
_TEXT = re.compile(r"<text\b([^>]*)>(.*?)</text>", re.S)
_TSPAN = re.compile(r"<tspan\b([^>]*)>(.*?)</tspan>", re.S)
_FAMILY = re.compile(r"font-family=\"'([^']+)'")
_WEIGHT = re.compile(r'font-weight="(\d+)"')
_TAG = re.compile(r"<[^>]+>")


def drawn_text(svg: str) -> dict[tuple[str, int], str]:
    """The characters the SVG draws in each (family, weight), so each embedded font carries only those."""
    found: dict[tuple[str, int], set[str]] = {}

    def add(family, weight, inner):
        found.setdefault((family, weight), set()).update(html.unescape(_TAG.sub("", inner)))

    for attrs, inner in _TEXT.findall(svg):
        family = _FAMILY.search(attrs)
        if not family or family.group(1) not in FONTS:
            continue
        weight = _WEIGHT.search(attrs)
        weight = int(weight.group(1)) if weight else 400
        for span_attrs, span in _TSPAN.findall(inner):
            span_weight = _WEIGHT.search(span_attrs)
            add(family.group(1), int(span_weight.group(1)) if span_weight else weight, span)
        add(family.group(1), weight, _TSPAN.sub("", inner))
    return {key: "".join(sorted(chars)) for key, chars in found.items() if chars}


@lru_cache(maxsize=None)
def _static(file: str, weight: int) -> bytes:
    """One weight of a variable font, as a plain (static) TrueType font."""
    from fontTools.varLib import instancer

    font = TTFont(FONT_DIR / file)
    axis = next(a for a in font["fvar"].axes if a.axisTag == "wght")
    font = instancer.instantiateVariableFont(font, {"wght": min(max(weight, axis.minValue), axis.maxValue)})
    out = io.BytesIO()
    font.flavor = None
    font.save(out)
    return out.getvalue()


@lru_cache(maxsize=None)
def _font_bytes(file: str, weight: int, chars: str) -> bytes:
    font = TTFont(io.BytesIO(_static(file, weight)))
    options = _subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["*"]
    options.name_IDs = ["*"]  # keep the copyright, trademark and licence records
    options.name_languages = ["*"]
    options.notdef_outline = True
    options.hinting = False
    subsetter = _subset.Subsetter(options)
    subsetter.populate(unicodes={ord(c) for c in chars} | {0x20})
    subsetter.subset(font)
    out = io.BytesIO()
    font.flavor = "woff2"
    font.save(out)
    return out.getvalue()


def font_css(svg: str) -> str:
    """@font-face rules for the fonts the SVG draws with: one static, cut-down face per family and weight."""
    rules = []
    if _subset is None:  # no fontTools: embed each whole variable font once
        for family, (file, weights) in FONTS.items():
            if re.search(r"font-family[=:]\"?'" + re.escape(family) + "'", svg):
                data = base64.b64encode((FONT_DIR / file).read_bytes()).decode()
                rules.append(f"@font-face{{font-family:'{family}';font-weight:{weights};font-display:block;"
                             f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
        return "".join(rules)
    for (family, weight), chars in sorted(drawn_text(svg).items()):
        data = base64.b64encode(_font_bytes(FONTS[family][0], weight, chars)).decode()
        rules.append(f"@font-face{{font-family:'{family}';font-weight:{weight};font-display:block;"
                     f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    return "".join(rules)


@lru_cache(maxsize=None)
def _advances(family: str, weight: int) -> dict[str, float]:
    """Advance width of each character, in em, at one weight of a family."""
    font = TTFont(io.BytesIO(_static(FONTS[family][0], weight)))
    upm = font["head"].unitsPerEm
    hmtx = font["hmtx"]
    return {chr(cp): hmtx[glyph][0] / upm for cp, glyph in font.getBestCmap().items()}


def text_width(text: str, size: float, family: str = "Ledger Sans", weight: int = 400) -> float:
    if family == "Ledger Mono":
        return len(text) * MONO_W * size
    if TTFont is None:  # a rough average, good enough to lay out
        return len(text) * size * (0.5 + max(weight - 400, 0) / 4000)
    advances = _advances(family, weight)
    return sum(advances.get(c, 0.55) for c in text) * size


def wrap(text: str, size: float, width: float, family: str = "Ledger Sans", weight: int = 400) -> list[str]:
    """Greedy word wrap measured with the real font."""
    if TTFont is None:
        return _wrap(text, int(width / (size * 0.5)))
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and text_width(trial, size, family, weight) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + ([line] if line else [])


def mono_width(text: str, size: float, track: float = 0.0) -> float:
    return len(text) * MONO_W * size + track * max(len(text) - 1, 0)


# ── text ───────────────────────────────────────────────────────────────────
def mono(x, y, text, size, fill, *, anchor="start", weight=None, cls=None, attrs="", track=0.0):
    """Monospace text pinned to its exact width, so layouts never depend on the font.

    `track` adds letter-spacing, in px, between glyphs.
    """
    extra = f' font-weight="{weight}"' if weight else ""
    extra += f' class="{cls}"' if cls else ""
    extra += f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (
        f'<text x="{num(x)}" y="{num(y)}" font-family="{MONO}" font-size="{num(size)}" fill="{fill}"'
        f' textLength="{num(mono_width(text, size, track))}" lengthAdjust="spacing" xml:space="preserve"'
        f"{extra}{attrs}>{esc(text)}</text>"
    )


def kicker(x, y, text, size, fill, *, anchor="start", attrs=""):
    """The broadsheet's small label: monospace capitals, spaced out."""
    return mono(x, y, text.upper(), size, fill, anchor=anchor, weight=650, track=0.12 * size, attrs=attrs)


def kicker_width(text: str, size: float) -> float:
    return mono_width(text.upper(), size, 0.12 * size)


def sans(x, y, text, size, fill, *, weight=400, anchor="start", cls=None, attrs=""):
    extra = f' class="{cls}"' if cls else ""
    extra += f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (
        f'<text x="{num(x)}" y="{num(y)}" font-family="{SANS}" font-size="{num(size)}"'
        f' font-weight="{weight}" fill="{fill}"{extra}{attrs}>{esc(text)}</text>'
    )


DISPLAY_WEIGHT = 800
TRACK = -0.03  # headline letter-spacing, in em


def display(x, y, text, size, fill, *, anchor="start", cls=None, attrs="", weight=DISPLAY_WEIGHT):
    """Headline text: the serif, heavy and set tight."""
    extra = f' class="{cls}"' if cls else ""
    extra += f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (
        f'<text x="{num(x)}" y="{num(y)}" font-family="{SERIF}" font-size="{num(size)}" font-weight="{weight}"'
        f' letter-spacing="{num(TRACK * size)}" fill="{fill}"{extra}{attrs}>{esc(text)}</text>'
    )


def display_width(text: str, size: float, weight: int = DISPLAY_WEIGHT) -> float:
    """Width of display() text, tracking included."""
    return text_width(text, size, "Ledger Serif", weight) + TRACK * size * max(len(text) - 1, 0)


# ── shapes and documents ───────────────────────────────────────────────────
def frame(w, h, uid, *, fill=None, stroke=None):
    """A square panel and its border. Returns (defs, background, border); draw the border last."""
    defs = f'<clipPath id="{uid}-clip"><rect width="{w}" height="{h}"/></clipPath>'
    background = f'<rect width="{w}" height="{h}" fill="{fill or C.PANEL}"/>'
    border = f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{stroke or C.LINE}"/>'
    return defs, background, border


def highlight(x, baseline, width, size, *, delay=0.0):
    """Marks a phrase with a sheen-coloured underline that swipes in from the left once, `delay` seconds after load.

    Draw it before the text.
    """
    y, h = baseline + 0.16 * size, max(0.08 * size, 2.0)
    return (f'<rect x="{num(x)}" y="{num(y)}" width="{num(width)}" height="{num(h)}" fill="{C.HILITE}"'
            f' class="swipe" style="animation-delay:{num(delay)}s"/>')


def sheen(w, h, *, delay=0.0, period=14.0, strength=1.0):
    """The portfolio's slow band of light across satin: it crosses the panel, then rests till the next pass.

    Returns (css, svg); draw the svg above the panel's background and below its words. The band is a stack of
    faint strips, widest at the bottom of the stack, so it is brightest at its middle without a gradient.
    """
    name = f"sh{int(w)}x{int(h)}"
    band = 0.32 * min(w, 900)
    cross = min(55.0, 100 * (2.4 + w / 900) / period)  # the share of the period spent crossing
    strips = "".join(f'<rect x="{num(-k * band / 12)}" y="{num(-h * .3)}" width="{num(k * band / 6)}"'
                     f' height="{num(h * 1.6)}" fill="#fff" fill-opacity="{num(.016 * strength)}"/>' for k in range(1, 7))
    css = (f".{name}{{animation:{name} {num(period)}s cubic-bezier(.45,0,.25,1) infinite both}}"
           f"@keyframes {name}{{0%{{transform:translateX({num(-band)}px) skewX(-14deg)}}"
           f"{num(cross)}%,100%{{transform:translateX({num(w + band + h * .5)}px) skewX(-14deg)}}}}")
    return css, f'<g class="{name}" style="animation-delay:{num(delay)}s">{strips}</g>'


SWIPE_CSS = (
    ".swipe{transform-box:fill-box;transform-origin:0 50%;animation:swipe .9s cubic-bezier(.65,0,.2,1) both}"
    "@keyframes swipe{from{transform:scaleX(0)}to{transform:none}}"
)

def document(width, height, body, *, label, css="", defs=""):
    fonts = font_css(defs + body)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"'
        f' viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">'
        f"<title>{esc(label)}</title><style>{fonts}{BASE_CSS}{css}</style>"
        f"<defs>{defs}</defs>{body}</svg>\n"
    )


def discrete(attribute, frames, total, *, extra=""):
    """SMIL step animation from (time, value) frames, holding the last value.

    The first frame must be at t=0; every animation starts at load and runs
    `total` seconds, so elements stay hidden until their own moment arrives.
    """
    times = ";".join(f"{t / total:.5f}" if t else "0" for t, _ in frames)
    values = ";".join(v if isinstance(v, str) else num(v) for _, v in frames)
    return (
        f'<animate attributeName="{attribute}" values="{values}" keyTimes="{times}"'
        f' dur="{num(total)}s" calcMode="discrete" fill="freeze"{extra}/>'
    )
