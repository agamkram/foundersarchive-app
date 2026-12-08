#!/usr/bin/env python3
"""Build clean public-domain U.S. flag SVGs for historical star counts.

Uses the modern 19:10 proportions and U.S. flag colors. Star row patterns follow
the usual historical arrangements. Existing Commons downloads are left alone.
"""
from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "flags"

# width / height = 1.9
W, H = 1235, 650
# Current Design Guide-ish colors used by Commons current flag
RED = "#b31942"
WHITE = "#ffffff"
BLUE = "#0a3161"

# Historical star-row patterns (top → bottom). Prefer staggered when rows alternate length.
ROWS = {
    20: [4, 4, 4, 4, 4],
    21: [4, 4, 4, 5, 4],
    23: [4, 5, 5, 5, 4],
    24: [4, 4, 4, 4, 4, 4],
    25: [5, 5, 5, 5, 5],
    26: [5, 5, 5, 5, 6],
    27: [5, 5, 5, 5, 4, 3],
    28: [4, 4, 4, 4, 4, 4, 4],
    29: [5, 5, 5, 5, 5, 4],
    30: [5, 5, 5, 5, 5, 5],
    31: [5, 5, 5, 6, 5, 5],
    32: [4, 4, 4, 4, 4, 4, 4, 4],
    33: [5, 6, 5, 6, 5, 6],
    34: [5, 6, 6, 6, 6, 5],
    35: [5, 5, 5, 5, 5, 5, 5],
    36: [6, 6, 6, 6, 6, 6],
    37: [7, 7, 7, 8, 8],
    38: [8, 7, 8, 7, 8],
    43: [8, 7, 8, 7, 8, 5],
    44: [8, 7, 8, 7, 8, 6],
    45: [8, 7, 8, 8, 7, 7],
    46: [8, 7, 8, 8, 7, 8],
    48: [6, 6, 6, 6, 6, 6, 6, 6],
    49: [7, 7, 7, 7, 7, 7, 7],
    50: [6, 5, 6, 5, 6, 5, 6, 5, 6],
}


def star_path(cx: float, cy: float, r: float) -> str:
    pts = []
    for i in range(5):
        a = math.radians(-90 + i * 72)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        a2 = math.radians(-90 + i * 72 + 36)
        pts.append((cx + r * 0.382 * math.cos(a2), cy + r * 0.382 * math.sin(a2)))
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"


def circle_13() -> str:
    """Betsy Ross-style circle of 13."""
    parts = [
        f'<rect width="{W}" height="{H}" fill="{RED}"/>',
        f'<g fill="{WHITE}">',
    ]
    stripe_h = H / 13
    for i in range(1, 13, 2):
        parts.append(f'<rect y="{i * stripe_h:.2f}" width="{W}" height="{stripe_h:.2f}"/>')
    parts.append("</g>")
    canton_w = W * 0.4
    canton_h = stripe_h * 7
    parts.append(f'<rect width="{canton_w:.2f}" height="{canton_h:.2f}" fill="{BLUE}"/>')
    cx, cy = canton_w / 2, canton_h / 2
    r_ring = min(canton_w, canton_h) * 0.34
    r_star = r_ring * 0.18
    parts.append(f'<g fill="{WHITE}">')
    for i in range(13):
        a = math.radians(-90 + i * (360 / 13))
        sx = cx + r_ring * math.cos(a)
        sy = cy + r_ring * math.sin(a)
        parts.append(f'<path d="{star_path(sx, sy, r_star)}"/>')
    parts.append("</g>")
    return "\n".join(parts)


def rows_flag(stars: int, rows: list[int]) -> str:
    assert sum(rows) == stars, (stars, sum(rows), rows)
    parts = [
        f'<rect width="{W}" height="{H}" fill="{RED}"/>',
        f'<g fill="{WHITE}">',
    ]
    stripe_h = H / 13
    for i in range(1, 13, 2):
        parts.append(f'<rect y="{i * stripe_h:.2f}" width="{W}" height="{stripe_h:.2f}"/>')
    parts.append("</g>")
    canton_w = W * 0.4
    canton_h = stripe_h * 7
    parts.append(f'<rect width="{canton_w:.2f}" height="{canton_h:.2f}" fill="{BLUE}"/>')
    n_rows = len(rows)
    # Star radius ~ 80% of half-gap between rows.
    gap_y = canton_h / (n_rows + 1)
    max_cols = max(rows)
    gap_x = canton_w / (max_cols + 1)
    r = min(gap_x, gap_y) * 0.38
    parts.append(f'<g fill="{WHITE}">')
    for ri, cols in enumerate(rows):
        y = gap_y * (ri + 1)
        # Center shorter rows.
        start_x = (canton_w - (cols + 1) * gap_x) / 2 + gap_x
        if cols == max_cols:
            start_x = gap_x
        for ci in range(cols):
            x = start_x + ci * gap_x
            parts.append(f'<path d="{star_path(x, y, r)}"/>')
    parts.append("</g>")
    return "\n".join(parts)


def grand_union() -> str:
    """Continental Grand Union: British union canton + 13 stripes."""
    # Simplified union jack canton (readable at app size).
    parts = [
        f'<rect width="{W}" height="{H}" fill="{RED}"/>',
        f'<g fill="{WHITE}">',
    ]
    stripe_h = H / 13
    for i in range(1, 13, 2):
        parts.append(f'<rect y="{i * stripe_h:.2f}" width="{W}" height="{stripe_h:.2f}"/>')
    parts.append("</g>")
    canton_w = W * 0.4
    canton_h = stripe_h * 7
    # Blue field
    parts.append(f'<rect width="{canton_w:.2f}" height="{canton_h:.2f}" fill="#00247d"/>')
    # St George's / St Andrew's simplified white+red crosses
    cw, ch = canton_w, canton_h
    parts.append(
        f'<path d="M0,{ch/2:.2f} H{cw:.2f} M{cw/2:.2f},0 V{ch:.2f}" stroke="#ffffff" stroke-width="{ch*0.2:.2f}"/>'
    )
    parts.append(
        f'<path d="M0,{ch/2:.2f} H{cw:.2f} M{cw/2:.2f},0 V{ch:.2f}" stroke="#cf142b" stroke-width="{ch*0.08:.2f}"/>'
    )
    parts.append(
        f'<path d="M0,0 L{cw:.2f},{ch:.2f} M{cw:.2f},0 L0,{ch:.2f}" stroke="#ffffff" stroke-width="{ch*0.08:.2f}"/>'
    )
    parts.append(
        f'<path d="M0,0 L{cw:.2f},{ch:.2f} M{cw:.2f},0 L0,{ch:.2f}" stroke="#cf142b" stroke-width="{ch*0.03:.2f}"/>'
    )
    return "\n".join(parts)


def wrap(body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
        f"{body}\n</svg>\n"
    )


def write_flag(name: str, body: str, overwrite: bool = False) -> None:
    path = OUT / name
    if path.exists() and path.stat().st_size > 200 and not overwrite:
        # Keep a downloaded Commons original when present.
        print(f"keep {name}", flush=True)
        return
    path.write_text(wrap(body), encoding="utf-8")
    print(f"wrote {name}", flush=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    # Prefer keeping downloaded originals; only fill gaps.
    write_flag("grand-union.svg", grand_union(), overwrite=not (OUT / "grand-union.svg").exists())
    write_flag("stars-13.svg", circle_13(), overwrite=not (OUT / "stars-13.svg").exists())
    for stars, rows in ROWS.items():
        name = f"stars-{stars}.svg"
        write_flag(name, rows_flag(stars, rows), overwrite=not (OUT / name).exists())
    # 15-star is special (15 stripes historically). Prefer Commons file; else approximate with 13 stripes + 15 stars.
    if not (OUT / "stars-15.svg").exists():
        write_flag("stars-15.svg", rows_flag(15, [3, 2, 3, 2, 3, 2]), overwrite=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
