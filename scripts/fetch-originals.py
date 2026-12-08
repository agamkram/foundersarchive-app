#!/usr/bin/env python3
"""Download National Archives charter scans and write web-sized copies.

Sources are public domain. Credit: National Archives.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image

# NARA charter scans are larger than Pillow’s default safety cap.
Image.MAX_IMAGE_PIXELS = 300_000_000

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "images" / "originals" / "raw"
OUT = ROOT / "images" / "originals"
DATA = ROOT / "data" / "originals.json"

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
NARA = "https://www.archives.gov/files/founding-docs/downloads"
VIEW_W = 2800
THUMB_W = 720
JPEG_Q = 85
THUMB_Q = 78

SOURCES = [
    {
        "id": "declaration",
        "title": "Declaration of Independence",
        "date": "1776-07-04",
        "docId": "declaration",
        "note": "The engrossed parchment. Ink has faded; the Stone engraving below is easier to read.",
        "file": "Declaration_Pg1of1_AC.jpg",
        "label": "Parchment",
    },
    {
        "id": "declaration-stone",
        "title": "Declaration — Stone engraving",
        "date": "1823",
        "docId": "declaration",
        "note": "William J. Stone’s 1823 engraving, made from the original. The usual readable image of the text.",
        "file": "Declaration_Engrav_Pg1of1_AC.jpg",
        "label": "Stone engraving",
    },
    {
        "id": "constitution-1",
        "title": "Constitution, page 1",
        "date": "1787-09-17",
        "docId": "constitution",
        "series": "constitution",
        "page": 1,
        "pages": 4,
        "note": "Preamble and Article I.",
        "file": "Constitution_Pg1of4_AC.jpg",
        "label": "Page 1",
    },
    {
        "id": "constitution-2",
        "title": "Constitution, page 2",
        "date": "1787-09-17",
        "docId": "constitution",
        "series": "constitution",
        "page": 2,
        "pages": 4,
        "note": "Article I continued; Article II begins.",
        "file": "Constitution_Pg2of4_AC.jpg",
        "label": "Page 2",
    },
    {
        "id": "constitution-3",
        "title": "Constitution, page 3",
        "date": "1787-09-17",
        "docId": "constitution",
        "series": "constitution",
        "page": 3,
        "pages": 4,
        "note": "Articles II–IV.",
        "file": "Constitution_Pg3of4_AC.jpg",
        "label": "Page 3",
    },
    {
        "id": "constitution-4",
        "title": "Constitution, page 4",
        "date": "1787-09-17",
        "docId": "constitution",
        "series": "constitution",
        "page": 4,
        "pages": 4,
        "note": "Articles V–VII and the signatures.",
        "file": "Constitution_Pg4of4_AC.jpg",
        "label": "Page 4",
    },
    {
        "id": "bill-of-rights",
        "title": "Bill of Rights",
        "date": "1789-09-25",
        "docId": "amendment-01",
        "note": "The enrolled joint resolution proposing twelve amendments. Ten were ratified in 1791.",
        "file": "Bill_of_Rights_Pg1of1_AC.jpg",
        "label": "Parchment",
    },
]


def fetch(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 100_000:
        print(f"  keep {dest.name}", flush=True)
        return
    print(f"  get {dest.name} …", flush=True)
    req = Request(
        url,
        headers={
            "User-Agent": UA,
            "Referer": "https://www.archives.gov/founding-docs/downloads",
            "Accept": "image/jpeg,image/*,*/*",
        },
    )
    with urlopen(req, timeout=180) as res:
        dest.write_bytes(res.read())
    print(f"    {dest.stat().st_size / 1e6:.1f} MB", flush=True)


def resize(src: Path, dest: Path, width: int, quality: int) -> dict:
    img = Image.open(src)
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    elif img.mode == "L":
        img = img.convert("RGB")
    w, h = img.size
    if w > width:
        nh = int(round(h * (width / w)))
        img = img.resize((width, nh), Image.Resampling.LANCZOS)
        w, h = img.size
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, "JPEG", quality=quality, optimize=True, progressive=True)
    return {"width": w, "height": h, "bytes": dest.stat().st_size}


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    items = []
    for spec in SOURCES:
        raw = RAW / spec["file"]
        fetch(f"{NARA}/{spec['file']}", raw)
        view_name = f"{spec['id']}.jpg"
        thumb_name = f"{spec['id']}-thumb.jpg"
        view = OUT / view_name
        thumb = OUT / thumb_name
        print(f"  resize {spec['id']}", flush=True)
        meta = resize(raw, view, VIEW_W, JPEG_Q)
        resize(raw, thumb, THUMB_W, THUMB_Q)
        item = {
            "id": spec["id"],
            "title": spec["title"],
            "date": spec["date"],
            "docId": spec["docId"],
            "note": spec["note"],
            "label": spec["label"],
            "src": f"images/originals/{view_name}",
            "thumb": f"images/originals/{thumb_name}",
            "width": meta["width"],
            "height": meta["height"],
            "fullUrl": f"{NARA}/{spec['file']}",
            "source": "National Archives",
            "sourceUrl": "https://www.archives.gov/founding-docs/downloads",
        }
        if spec.get("series"):
            item["series"] = spec["series"]
            item["page"] = spec["page"]
            item["pages"] = spec["pages"]
        items.append(item)
        print(f"    view {meta['width']}×{meta['height']} {meta['bytes']/1e6:.2f} MB", flush=True)

    payload = {
        "credit": "National Archives. Public domain.",
        "note": "Web-sized scans for reading in the app. Each page links to the full National Archives download.",
        "items": items,
    }
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {DATA.relative_to(ROOT)} ({len(items)} pages)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
