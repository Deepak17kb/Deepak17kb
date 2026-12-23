"""The portfolio's black satin, rendered as a seamless sheet that the README slides along its grain.

    pip install numpy pillow
    python scripts/silk.py

deepak17kb.github.io draws its front page's satin live with a WebGL shader
(js/live.js): slow folds running corner to corner that catch an ice-white
light. A README image can't run a shader, so this script evaluates the same
maths in numpy, once, over a long strip of cloth laid along the grain. The
strip repeats exactly after one period, so build_assets.py can tilt it to the
portfolio's angle and slide it forever: the folds flow past without a seam,
as they do on the portfolio.

To make the strip repeat, the fold frequencies are nudged to whole numbers of
waves per period (by under 1%), and the cloth's slow wobble is frozen in one
pose; the cursor and click gusts are left out, as an image can't see them.
Where words sit over the cloth, a soft mask quiets it, as the portfolio dims
its satin under its words. Both are saved under scripts/silk/ and committed,
so build_assets.py needs neither numpy nor Pillow unless the silk changes.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "silk"

REF = 380.0          # screen pixels per unit of cloth: the folds are the size they are in a 380px-tall hero
WAVES = 5            # whole folds per period along the grain
K1 = 6.6             # the main fold's frequency in the shader
PERIOD = 2 * math.pi * WAVES / K1   # length of cloth after which the strip repeats
GRAIN = (0.77, 0.64)                # the grain's direction, from the shader: p = (q.x*.77 + q.y*.64, q.y*.77 - q.x*.64)
POSE = 4.0           # the moment of the shader whose wobble and lights are frozen
SPEED = 0.34 / K1 * 1.4             # cloth units a second: the shader's fold speed, a touch quicker

# name: (width, height, raster scale, quiet zone, JPEG quality)
# The quiet zone dims the cloth where text sits: ("left", where it stops), ("centre", half-width) or None.
SHEETS = {
    "hero": (1200, 380, 0.62, ("left", 0.56), 82),
    "footer": (1200, 180, 0.55, ("centre", 0.36), 80),
    "ribbon": (1200, 72, 0.3, ("left", 0.42), 72),   # the section heads: a thin ribbon of the same cloth
}


def _snap(freq: float) -> float:
    """The nearest frequency with a whole number of waves per period."""
    return round(freq * PERIOD / (2 * math.pi)) * 2 * math.pi / PERIOD


B_X = _snap(11.5 * 0.8) / 11.5            # b's slope along the grain
A_F3 = _snap(23.0 + 9.0 * B_X) - 9.0 * B_X  # f3's weight on a
WOBBLE_X = _snap(2.0)                       # the small wobble's slope along the grain


def _smoothstep(e0, e1, x):
    import numpy as np

    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _cloth(px, py, t=POSE):
    """The shader's cloth() height, written in grain coordinates (px across the folds, py along them)."""
    import numpy as np

    a = px + 0.16 * np.sin(py * 2.1 + t * 0.31) + 0.07 * np.sin(py * 4.7 - t * 0.23 + px * WOBBLE_X)
    b = px * B_X + 0.24 * np.sin(py * 1.4 - t * 0.22 + 1.9) + 0.05 * np.sin(py * 5.9 + t * 0.27)
    f1 = np.sin(a * K1 + t * 0.34 + 1.1 * np.sin(py * 1.3 + t * 0.17))
    f2 = np.sin(b * 11.5 - t * 0.29 + 1.6 * np.sin(py * 1.9 - t * 0.14))
    f3 = np.sin(a * A_F3 + b * 9.0 + t * 0.4)
    c1 = 1.0 - np.sqrt(f1 * f1 + 0.012)  # folds with a soft valley and a crisp crest
    c2 = 1.0 - np.sqrt(f2 * f2 + 0.03)
    return c1 * c1 * 0.115 + c2 * c2 * 0.045 * (0.55 + 0.45 * f1) + f3 * 0.0035 * (1.0 - c1) + f1 * 0.03


def _norm(v):
    import numpy as np

    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def _to_screen_q(px, py):
    """Grain coordinates back to the shader's screen coordinates q (y up), inverting its tilt exactly."""
    gx, gy = GRAIN
    det = gx * gx + gy * gy
    return (gx * px - gy * py) / det, (gy * px + gx * py) / det


def shade(px, py):
    """The satin's colour at grain coordinates, as sRGB values in 0..1 (the shader's lighting, lights frozen)."""
    import numpy as np

    e = 0.0035
    h = _cloth(px, py)
    # The shader differentiates along screen x and y; carry those steps into grain coordinates.
    gx, gy = GRAIN
    hx = _cloth(px + e * gx, py - e * gy)
    hy = _cloth(px + e * gy, py + e * gx)
    sx, sy = (hx - h) / e, (hy - h) / e
    n = np.stack([-sx * 1.15, -sy * 1.15, np.ones_like(h)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    v = np.array([0.0, 0.0, 1.0])
    l = _norm([-0.75 + 0.3 * np.sin(POSE * 0.16), 0.6, 0.75])
    k = _norm([0.85, -0.35 + 0.25 * np.cos(POSE * 0.13), 0.5])
    d1 = np.maximum(n @ l, 0.0)
    d2 = np.maximum(n @ k, 0.0)
    sheen = np.maximum(n @ _norm(l + v), 0.0) ** 30
    edge = np.maximum(n @ _norm(k + v), 0.0) ** 40
    lit = _smoothstep(-0.04, 0.11, h)
    col = (np.array([0.012, 0.013, 0.019])
           + (np.array([0.20, 0.215, 0.27]) * (d1 * d1)[..., None] + np.array([0.10, 0.11, 0.15]) * d2[..., None])
           * (0.2 + 0.8 * lit)[..., None])
    col += np.array([0.62, 0.66, 0.78]) * (sheen * 0.72)[..., None] + np.array([0.74, 0.78, 0.92]) * (edge * 0.78)[..., None]
    return np.clip(col, 0.0, 1.0)


def sheet(name: str) -> tuple[bytes, dict]:
    """A sheet's strip of cloth as a JPEG, and how to lay it on the image (see build_assets.satin)."""
    import io

    import numpy as np
    from PIL import Image

    w, h, scale, _, quality = SHEETS[name]
    drift = 24.0  # screen pixels of slack round the edges
    # The image's corners in shader coordinates, with slack, then the strip of grain that covers them.
    corners = [((x - w / 2) / REF, (h / 2 - y) / REF) for x in (-drift, w + drift) for y in (-drift, h + drift)]
    gx, gy = GRAIN
    pxs = [qx * gx + qy * gy for qx, qy in corners]
    pys = [qy * gx - qx * gy for qx, qy in corners]
    p0, q1 = min(pxs), max(pys)
    span_x, span_y = max(pxs) - p0 + PERIOD, q1 - min(pys)
    ds = 1.0 / (REF * scale)  # cloth units per texture pixel
    tw, th = math.ceil(span_x / ds), math.ceil(span_y / ds)
    u = p0 + (np.arange(tw) + 0.5) * ds
    v = q1 - (np.arange(th) + 0.5) * ds
    px, py = np.meshgrid(u, v)
    col = shade(px, py)
    img = Image.fromarray(np.round(col * 255).astype(np.uint8), "RGB")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality, optimize=True, progressive=True, subsampling=0)
    meta = dict(p0=p0, q1=q1, ds=ds, width=tw, height=th, period_px=PERIOD / ds,
                seconds=PERIOD / SPEED, ref=REF, grain=GRAIN)
    return buf.getvalue(), meta


def quiet_mask(name: str) -> bytes | None:
    """A small black PNG whose alpha quiets the cloth under the words; the browser scales it up smoothly."""
    import io

    import numpy as np
    from PIL import Image

    w, h, _, quiet, _ = SHEETS[name]
    mw, mh = 160, max(8, round(160 * h / w))
    ux = (np.arange(mw) + 0.5) / mw
    uy = 1.0 - (np.arange(mh) + 0.5) / mh  # 0 at the bottom, as in the shader
    fx, fy = np.meshgrid(ux, uy)
    keep = np.ones_like(fx)
    if quiet:
        kind, reach = quiet
        if kind == "left":
            keep *= 1.0 - _smoothstep(reach, reach * 0.45, fx) * 0.72
        else:
            keep *= 1.0 - _smoothstep(reach, reach * 0.4, np.abs(fx - 0.5)) * 0.62
    keep *= 0.78 + 0.22 * _smoothstep(0.0, 0.55, fy)
    alpha = np.round((1.0 - keep) * 255).astype(np.uint8)
    rgba = np.zeros((mh, mw, 4), np.uint8)
    rgba[..., 3] = alpha
    buf = io.BytesIO()
    Image.fromarray(rgba, "RGBA").save(buf, "PNG", optimize=True)
    return buf.getvalue()


def render(names=None) -> None:
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*-[0-9].jpg"):  # frames from the earlier crossfade version
        old.unlink()
    for name in SHEETS:
        if names and name not in names:
            continue
        jpeg, meta = sheet(name)
        (OUT / f"{name}.jpg").write_bytes(jpeg)
        (OUT / f"{name}.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
        (OUT / f"{name}-quiet.png").write_bytes(quiet_mask(name))
        print(f"{name}.jpg  {meta['width']}x{meta['height']}  {len(jpeg) / 1024:5.1f} KB"
              f"  repeats every {meta['period_px']:.0f}px, {meta['seconds']:.0f}s")


def load(name: str) -> tuple[bytes, dict, bytes]:
    """A sheet's JPEG, its layout and its quiet mask, rendering them first if they are missing."""
    files = [OUT / f"{name}.jpg", OUT / f"{name}.json", OUT / f"{name}-quiet.png"]
    if not all(f.exists() for f in files):
        render([name])
    return files[0].read_bytes(), json.loads(files[1].read_text(encoding="utf-8")), files[2].read_bytes()


if __name__ == "__main__":
    render()
