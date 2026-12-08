#!/usr/bin/env python3
"""Founders Archive icons — founding-era flag on a dark field."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]

BG = (18, 21, 24)
PANEL = (26, 29, 33)
NAVY = (12, 36, 84)
RED = (178, 34, 52)
WHITE = (245, 245, 242)
GOLD = (224, 192, 74)


def star(cx: float, cy: float, r: float) -> list[tuple[float, float]]:
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        rad = r if i % 2 == 0 else r * 0.40
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return pts


def wave_x(x: float, y: float, top: float, bot: float, amp: float) -> float:
    """Horizontal shift for a soft cloth wave."""
    t = (y - top) / max(1.0, bot - top)
    return amp * math.sin(t * math.pi * 1.15)


def build_icon(size: int, maskable: bool = False) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (*BG, 255))
    draw = ImageDraw.Draw(canvas)

    # Soft plate behind the flag
    pad = int(size * (0.16 if maskable else 0.08))
    draw.rounded_rectangle(
        (pad, pad, size - pad, size - pad),
        radius=int(size * 0.16),
        fill=(*PANEL, 255),
    )

    # Flag bounds (tilted slightly for life)
    fx0 = size * (0.18 if maskable else 0.14)
    fy0 = size * (0.22 if maskable else 0.18)
    fw = size * (0.68 if maskable else 0.72)
    fh = size * (0.52 if maskable else 0.56)
    fx1, fy1 = fx0 + fw, fy0 + fh
    amp = size * 0.028

    # Drop shadow under the cloth
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for y in range(int(fy0), int(fy1) + 1):
        dx = wave_x(0, y, fy0, fy1, amp)
        sd.line(
            (fx0 + dx + size * 0.02, y + size * 0.02, fx1 + dx + size * 0.02, y + size * 0.02),
            fill=(0, 0, 0, 70),
            width=max(2, size // 90),
        )
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(radius=size // 40)))
    draw = ImageDraw.Draw(canvas)

    # Stripes (7 red / 6 white) with a soft wave
    stripe_h = fh / 13.0
    for i in range(13):
        y0 = fy0 + i * stripe_h
        y1 = fy0 + (i + 1) * stripe_h
        color = RED if i % 2 == 0 else WHITE
        # Build a wavy quad
        steps = max(12, size // 16)
        top = []
        bot = []
        for s in range(steps + 1):
            t = s / steps
            x = fx0 + fw * t
            top.append((x + wave_x(x, y0, fy0, fy1, amp), y0))
            bot.append((x + wave_x(x, y1, fy0, fy1, amp), y1))
        draw.polygon(top + list(reversed(bot)), fill=(*color, 255))

    # Canton — founding circle of 13 stars
    canton_w = fw * 0.40
    canton_h = stripe_h * 7
    # Canton as filled wavy region
    steps = max(12, size // 16)
    top = []
    bot = []
    for s in range(steps + 1):
        t = s / steps
        x = fx0 + canton_w * t
        top.append((x + wave_x(x, fy0, fy0, fy1, amp), fy0))
        bot.append((x + wave_x(x, fy0 + canton_h, fy0, fy1, amp), fy0 + canton_h))
    draw.polygon(top + list(reversed(bot)), fill=(*NAVY, 255))

    # 13 stars in a circle (Betsy Ross) — slightly bold so they survive favicon size
    cx = fx0 + canton_w * 0.50 + wave_x(0, fy0 + canton_h * 0.5, fy0, fy1, amp * 0.6)
    cy = fy0 + canton_h * 0.50
    ring = min(canton_w, canton_h) * 0.34
    star_r = min(canton_w, canton_h) * 0.095
    for i in range(13):
        ang = math.radians(-90 + i * (360 / 13))
        sx = cx + ring * math.cos(ang)
        sy = cy + ring * math.sin(ang)
        draw.polygon(star(sx, sy, star_r), fill=(*WHITE, 255))

    # Slim gold staff on the hoist
    staff_x = fx0 - size * 0.018
    draw.rounded_rectangle(
        (staff_x, fy0 - size * 0.01, staff_x + max(2, size // 55), fy1 + size * 0.01),
        radius=max(1, size // 120),
        fill=(*GOLD, 255),
    )
    # Finial
    fr = max(2, size // 48)
    draw.ellipse(
        (staff_x + max(1, size // 110) - fr, fy0 - size * 0.035 - fr,
         staff_x + max(1, size // 110) + fr, fy0 - size * 0.035 + fr),
        fill=(*GOLD, 255),
    )

    return canvas


def save_icons() -> None:
    icon_512 = build_icon(512).convert("RGB")
    icon_512.save(ROOT / "icon-512.png", "PNG", optimize=True)
    icon_512.resize((192, 192), Image.Resampling.LANCZOS).save(
        ROOT / "icon-192.png", "PNG", optimize=True
    )
    icon_512.resize((180, 180), Image.Resampling.LANCZOS).save(
        ROOT / "apple-touch-icon.png", "PNG", optimize=True
    )
    fav32 = icon_512.resize((32, 32), Image.Resampling.LANCZOS)
    fav32.save(ROOT / "favicon-32.png", "PNG", optimize=True)
    icon_512.resize((64, 64), Image.Resampling.LANCZOS).save(
        ROOT / "favicon-64.png", "PNG", optimize=True
    )
    build_icon(512, maskable=True).convert("RGB").save(
        ROOT / "icon-maskable-512.png", "PNG", optimize=True
    )
    ico_sizes = [(16, 16), (32, 32), (48, 48)]
    ico_imgs = [icon_512.resize(s, Image.Resampling.LANCZOS) for s in ico_sizes]
    ico_imgs[-1].save(
        ROOT / "favicon.ico",
        format="ICO",
        sizes=ico_sizes,
        append_images=ico_imgs[:-1],
    )
    print("Wrote flag icons in", ROOT)


if __name__ == "__main__":
    save_icons()
