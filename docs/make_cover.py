"""Textless cover: three clouds side by side, each holding the same three-agent loop
(the same research, judge and build cycle on three native stacks).

Drawn at 2x and downsampled; written at 1376x578 (dev.to) and 1200x675 (Builder
Center), each named by a hash of its bytes.

    python3 docs/make_cover.py docs
"""

import hashlib
import io
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

SURFACE = (26, 26, 25)
PAPER = (236, 233, 224)
MUTED = (128, 127, 120)
BLUE = (57, 135, 229)
ORANGE = (217, 89, 38)
GREEN = (74, 160, 110)


def cloud(d, cx, cy, w, fill):
    """A flat cloud: a rounded base plus three bumps."""
    h = w * 0.42
    d.rounded_rectangle([cx - w / 2, cy - h * 0.1, cx + w / 2, cy + h / 2], h * 0.3, fill=fill)
    for dx, r in [(-0.25, 0.22), (0.02, 0.32), (0.27, 0.2)]:
        x, rr = cx + dx * w, r * w
        d.ellipse([x - rr, cy - rr * 0.55 - rr, x + rr, cy - rr * 0.55 + rr], fill=fill)


def loop(d, cx, cy, r, u, dot_colors):
    """A circular arrow through three agents."""
    width = int(9 * u)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=-60, end=250, fill=SURFACE, width=width)
    tip_angle = math.radians(250)
    tip = (cx + r * math.cos(tip_angle), cy + r * math.sin(tip_angle))
    tangent = tip_angle + math.pi / 2
    s = 22 * u
    pts = [
        (tip[0] + s * math.cos(tangent), tip[1] + s * math.sin(tangent)),
        (tip[0] + s * 0.6 * math.cos(tangent + 2.3), tip[1] + s * 0.6 * math.sin(tangent + 2.3)),
        (tip[0] + s * 0.6 * math.cos(tangent - 2.3), tip[1] + s * 0.6 * math.sin(tangent - 2.3)),
    ]
    d.polygon(pts, fill=SURFACE)
    for ang, col in zip([150, 30, 270], dot_colors):
        a = math.radians(ang)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        rr = 17 * u
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col, outline=SURFACE, width=int(5 * u))


def draw(w, h):
    u = 2 * min(w / 1376, h / 578)
    W, H = w * 2, h * 2
    img = Image.new("RGB", (W, H), SURFACE)
    d = ImageDraw.Draw(img)
    cw = W * 0.27
    cy = H * 0.52
    for i, (fill, dots) in enumerate(
        [(BLUE, [PAPER, ORANGE, SURFACE]), (ORANGE, [PAPER, BLUE, SURFACE]), (PAPER, [BLUE, ORANGE, MUTED])]
    ):
        cx = W * (0.2 + 0.3 * i)
        cloud(d, cx, cy, cw, fill)
        loop(d, cx, cy + cw * 0.06, cw * 0.14, u, dots)
    # one line linking the three clouds: the A2A protocol they all speak
    y = cy + cw * 0.36
    d.line([W * 0.08, y, W * 0.92, y], fill=MUTED, width=int(6 * u))
    for i in range(3):
        x = W * (0.2 + 0.3 * i)
        d.line([x, cy + cw * 0.24, x, y], fill=MUTED, width=int(6 * u))
    return img.resize((w, h), Image.LANCZOS)


def save(img, out, stem):
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    data = buf.getvalue()
    path = out / f"{stem}.{hashlib.sha256(data).hexdigest()[:8]}.jpg"
    path.write_bytes(data)
    print(f"wrote {path.name}  {img.size[0]}x{img.size[1]}  {len(data) // 1024} KB")


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    save(draw(1376, 578), out, "devto-cover")
    save(draw(1200, 675), out, "builder-cover")
