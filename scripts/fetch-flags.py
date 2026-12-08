#!/usr/bin/env python3
"""Download public-domain U.S. flag SVGs (then → now) and write data/flags.json.

SVGs are the highest-resolution form: they scale cleanly. Credit Wikimedia Commons.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images" / "flags"
DATA = ROOT / "data" / "flags.json"
UA = "FoundersArchive/1.0 (markmaga.com; civic reader; public-domain flags)"

# Official national flags by star count, plus the Grand Union that flew before the Flag Act.
# Commons titles use an en dash (–) in most date ranges.
FLAGS = [
    {
        "id": "grand-union",
        "title": "Grand Union Flag",
        "stars": 0,
        "start": "1775",
        "end": "1777",
        "note": "Flown by the Continental Army before the Flag Act of 1777: British union in the canton, thirteen American stripes.",
        "titles": ["File:Flag of the United States (1776–1777).svg"],
    },
    {
        "id": "stars-13",
        "title": "13 stars",
        "stars": 13,
        "start": "1777",
        "end": "1795",
        "note": "Flag Act of June 14, 1777. Thirteen stars for the thirteen states. The circular “Betsy Ross” arrangement is the best-known early pattern.",
        "titles": ["File:Betsy Ross flag.svg", "File:Flag of the United States (1777–1795).svg"],
    },
    {
        "id": "stars-15",
        "title": "15 stars — Star-Spangled Banner",
        "stars": 15,
        "start": "1795",
        "end": "1818",
        "note": "Fifteen stars and fifteen stripes after Vermont and Kentucky. The garrison flag that inspired the national anthem.",
        "titles": ["File:Flag of the United States (1795–1818).svg"],
    },
    {
        "id": "stars-20",
        "title": "20 stars",
        "stars": 20,
        "start": "1818",
        "end": "1819",
        "note": "Congress fixed the stripes at thirteen again and added a star for each new state.",
        "titles": ["File:Flag of the United States (1818–1819).svg"],
    },
    {
        "id": "stars-21",
        "title": "21 stars",
        "stars": 21,
        "start": "1819",
        "end": "1820",
        "note": "Illinois joins the Union.",
        "titles": ["File:Flag of the United States (1819–1820).svg"],
    },
    {
        "id": "stars-23",
        "title": "23 stars",
        "stars": 23,
        "start": "1820",
        "end": "1822",
        "note": "Alabama and Maine.",
        "titles": ["File:Flag of the United States (1820–1822).svg"],
    },
    {
        "id": "stars-24",
        "title": "24 stars",
        "stars": 24,
        "start": "1822",
        "end": "1836",
        "note": "Missouri.",
        "titles": ["File:Flag of the United States (1822–1836).svg"],
    },
    {
        "id": "stars-25",
        "title": "25 stars",
        "stars": 25,
        "start": "1836",
        "end": "1837",
        "note": "Arkansas.",
        "titles": ["File:Flag of the United States (1836–1837).svg"],
    },
    {
        "id": "stars-26",
        "title": "26 stars",
        "stars": 26,
        "start": "1837",
        "end": "1845",
        "note": "Michigan.",
        "titles": ["File:Flag of the United States (1837–1845).svg"],
    },
    {
        "id": "stars-27",
        "title": "27 stars",
        "stars": 27,
        "start": "1845",
        "end": "1846",
        "note": "Florida.",
        "titles": ["File:Flag of the United States (1845–1846).svg"],
    },
    {
        "id": "stars-28",
        "title": "28 stars",
        "stars": 28,
        "start": "1846",
        "end": "1847",
        "note": "Texas.",
        "titles": ["File:Flag of the United States (1846–1847).svg"],
    },
    {
        "id": "stars-29",
        "title": "29 stars",
        "stars": 29,
        "start": "1847",
        "end": "1848",
        "note": "Iowa.",
        "titles": ["File:Flag of the United States (1847–1848).svg"],
    },
    {
        "id": "stars-30",
        "title": "30 stars",
        "stars": 30,
        "start": "1848",
        "end": "1851",
        "note": "Wisconsin.",
        "titles": ["File:Flag of the United States (1848–1851).svg"],
    },
    {
        "id": "stars-31",
        "title": "31 stars",
        "stars": 31,
        "start": "1851",
        "end": "1858",
        "note": "California.",
        "titles": ["File:Flag of the United States (1851–1858).svg"],
    },
    {
        "id": "stars-32",
        "title": "32 stars",
        "stars": 32,
        "start": "1858",
        "end": "1859",
        "note": "Minnesota.",
        "titles": ["File:Flag of the United States (1858–1859).svg"],
    },
    {
        "id": "stars-33",
        "title": "33 stars",
        "stars": 33,
        "start": "1859",
        "end": "1861",
        "note": "Oregon.",
        "titles": ["File:Flag of the United States (1859–1861).svg"],
    },
    {
        "id": "stars-34",
        "title": "34 stars",
        "stars": 34,
        "start": "1861",
        "end": "1863",
        "note": "Kansas. Kept flying through the Civil War with stars for every state in the Union as claimed.",
        "titles": ["File:Flag of the United States (1861–1863).svg"],
    },
    {
        "id": "stars-35",
        "title": "35 stars",
        "stars": 35,
        "start": "1863",
        "end": "1865",
        "note": "West Virginia.",
        "titles": [
            "File:Flag of the United States of America (1863–1865).svg",
            "File:Flag of the United States (1863–1865, 3-2 aspect ratio).svg",
        ],
    },
    {
        "id": "stars-36",
        "title": "36 stars",
        "stars": 36,
        "start": "1865",
        "end": "1867",
        "note": "Nevada.",
        "titles": ["File:Flag of the United States (1865–1867).svg"],
    },
    {
        "id": "stars-37",
        "title": "37 stars",
        "stars": 37,
        "start": "1867",
        "end": "1877",
        "note": "Nebraska.",
        "titles": ["File:Flag of the United States (1867–1877).svg"],
    },
    {
        "id": "stars-38",
        "title": "38 stars",
        "stars": 38,
        "start": "1877",
        "end": "1890",
        "note": "Colorado.",
        "titles": ["File:Flag of the United States (1877–1890).svg"],
    },
    {
        "id": "stars-43",
        "title": "43 stars",
        "stars": 43,
        "start": "1890",
        "end": "1891",
        "note": "North Dakota, South Dakota, Montana, Washington, Idaho.",
        "titles": ["File:Flag of the United States (1890–1891).svg"],
    },
    {
        "id": "stars-44",
        "title": "44 stars",
        "stars": 44,
        "start": "1891",
        "end": "1896",
        "note": "Wyoming.",
        "titles": ["File:Flag of the United States (1891–1896).svg"],
    },
    {
        "id": "stars-45",
        "title": "45 stars",
        "stars": 45,
        "start": "1896",
        "end": "1908",
        "note": "Utah.",
        "titles": [
            "File:Flag of the United States of America (1896–1908).svg",
            "File:Flag of the United States (1896–1908).svg",
            "File:Flag of the United States (1896-1908, 3-2 aspect ratio).svg",
        ],
    },
    {
        "id": "stars-46",
        "title": "46 stars",
        "stars": 46,
        "start": "1908",
        "end": "1912",
        "note": "Oklahoma.",
        "titles": [
            "File:Flag of the United States (1908–1912).svg",
            "File:Flag of the United States (1908-1912, 3-2 aspect ratio).svg",
        ],
    },
    {
        "id": "stars-48",
        "title": "48 stars",
        "stars": 48,
        "start": "1912",
        "end": "1959",
        "note": "New Mexico and Arizona. Flew for 47 years, the longest of any pattern until the 50-star flag passed it in 2007.",
        "titles": ["File:Flag of the United States (1912-1959).svg", "File:Flag of the United States (1912–1959).svg"],
    },
    {
        "id": "stars-49",
        "title": "49 stars",
        "stars": 49,
        "start": "1959",
        "end": "1960",
        "note": "Alaska.",
        "titles": [
            "File:Flag of the United States (1959–1960).svg",
            "File:Flag of the United States (1959-1960).svg",
            "File:US flag 49 stars.svg",
        ],
    },
    {
        "id": "stars-50",
        "title": "50 stars",
        "stars": 50,
        "start": "1960",
        "end": "present",
        "note": "Hawaii. The current Flag of the United States.",
        "titles": ["File:Flag of the United States.svg"],
    },
]


def commons_name(title: str) -> str:
    return title.replace("File:", "", 1).strip().replace(" ", "_")


def upload_urls(title: str) -> list[str]:
    """Direct Commons upload paths (MD5 layout) plus Special:FilePath fallback."""
    name = commons_name(title)
    digest = hashlib.md5(name.encode("utf-8")).hexdigest()
    enc = quote(name, safe="()–,-_")
    return [
        f"https://upload.wikimedia.org/wikipedia/commons/{digest[0]}/{digest[:2]}/{enc}",
        f"https://commons.wikimedia.org/wiki/Special:FilePath/{enc}",
    ]


def fetch_bytes(url: str) -> bytes:
    req = Request(url, headers={"User-Agent": UA, "Accept": "image/svg+xml,*/*"})
    with urlopen(req, timeout=60) as res:
        return res.read()


def download_first(titles: list[str], dest: Path) -> str | None:
    if dest.exists() and dest.stat().st_size > 200 and b"<svg" in dest.read_bytes()[:800].lower():
        return titles[0]
    last_err = None
    for title in titles:
        for url in upload_urls(title):
            try:
                data = fetch_bytes(url)
                if b"<svg" not in data[:2000].lower():
                    raise ValueError("response was not SVG")
                dest.write_bytes(data)
                return title
            except Exception as exc:  # noqa: BLE001 - try next URL/title
                last_err = exc
                time.sleep(0.4)
    if last_err:
        print(f"  fail {last_err}", flush=True)
    return None


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    items = []
    for i, spec in enumerate(FLAGS):
        print(f"{spec['id']} …", flush=True)
        dest = OUT / f"{spec['id']}.svg"
        title = download_first(spec["titles"], dest)
        if not title:
            print("  missing", flush=True)
            time.sleep(1.5)
            continue
        print(f"  {title} -> {dest.name} ({dest.stat().st_size} B)", flush=True)
        years = f"{spec['start']}–today" if spec["end"] == "present" else f"{spec['start']}–{spec['end']}"
        items.append(
            {
                "id": spec["id"],
                "title": spec["title"],
                "stars": spec["stars"],
                "start": spec["start"],
                "end": spec["end"],
                "years": years,
                "note": spec["note"],
                "src": f"images/flags/{spec['id']}.svg",
                "source": "Wikimedia Commons",
                "sourceTitle": title,
                "sourceUrl": "https://commons.wikimedia.org/wiki/" + quote(title.replace(" ", "_")),
            }
        )
        time.sleep(1.1)

    payload = {
        "credit": "Public-domain flag drawings from Wikimedia Commons.",
        "note": "United States flags from the Revolution to today. SVGs scale to any size — that is the highest resolution form.",
        "items": items,
    }
    DATA.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {DATA.relative_to(ROOT)} ({len(items)} flags)", flush=True)
    return 0 if len(items) >= 20 else 1


if __name__ == "__main__":
    raise SystemExit(main())
