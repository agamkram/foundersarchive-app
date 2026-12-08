#!/usr/bin/env python3
"""Founders Archive icons — dark civic field, gold 'We'."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BG = (18, 21, 24)
PANEL = (26, 29, 33)
GOLD = (224, 192, 74)
INK = (232, 234, 237)


def _font(size: int) -> ImageFont.ImageFont:
    for p in (
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        "/Library/Fonts/Georgia Bold.ttf",
    ):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def build_icon(size: int, maskable: bool = False) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (*BG, 255))
    draw = ImageDraw.Draw(canvas)
    pad = int(size * (0.18 if maskable else 0.10))
    draw.rounded_rectangle(
        (pad, pad, size - pad, size - pad),
        radius=int(size * 0.14),
        fill=(*PANEL, 255),
        outline=(255, 255, 255, 28),
        width=max(1, size // 128),
    )
    x0 = int(size * (0.28 if not maskable else 0.32))
    y0 = int(size * 0.24)
    y1 = int(size * 0.76)
    w = max(2, size // 48)
    draw.rounded_rectangle((x0, y0, x0 + w, y1), radius=w // 2, fill=(*GOLD, 255))

    f = _font(int(size * 0.34))
    s = "We"
    bbox = draw.textbbox((0, 0), s, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = int(size * 0.40)
    ty = int(size * 0.50 - th / 2 - bbox[1] * 0.12)
    draw.text((tx, ty), s, font=f, fill=(*GOLD, 255))
    return canvas


def save_icons() -> None:
    icon_512 = build_icon(512).convert("RGB")
    icon_512.save(ROOT / "icon-512.png", "PNG")
    icon_512.resize((192, 192), Image.Resampling.LANCZOS).save(ROOT / "icon-192.png", "PNG")
    icon_512.resize((180, 180), Image.Resampling.LANCZOS).save(
        ROOT / "apple-touch-icon.png", "PNG"
    )
    fav32 = icon_512.resize((32, 32), Image.Resampling.LANCZOS)
    fav32.save(ROOT / "favicon-32.png", "PNG")
    icon_512.resize((64, 64), Image.Resampling.LANCZOS).save(ROOT / "favicon-64.png", "PNG")
    build_icon(512, maskable=True).convert("RGB").save(ROOT / "icon-maskable-512.png", "PNG")
    ico_sizes = [(16, 16), (32, 32), (48, 48)]
    ico_imgs = [icon_512.resize(s, Image.Resampling.LANCZOS) for s in ico_sizes]
    ico_imgs[-1].save(
        ROOT / "favicon.ico",
        format="ICO",
        sizes=ico_sizes,
        append_images=ico_imgs[:-1],
    )
    print("Wrote icons in", ROOT)


if __name__ == "__main__":
    save_icons()
