#!/usr/bin/env python3
"""Pull public-domain founding texts and write data/*.json."""
from __future__ import annotations

import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import (  # noqa: E402
    AFTER_DOCS,
    ANTI_SERIES_ORDER,
    ANTI_SOURCES,
    CONVENTION_PLANS,
    EXTRA_CHARTERS,
    GROUP_LABELS,
    GROUP_ORDER,
    RATIFICATION_DEBATES,
    RATIFICATION_INSTRUMENTS,
)
from curated import (  # noqa: E402
    CLAUSE_HOOKS,
    FAQ,
    FED_SUMMARIES,
    GLOSSARY,
    MADISON_DAYS,
    THEN_NOW,
    build_who,
)

UA = "FoundersArchive/1.0 (markmaga.com; civic reader; public-domain bake)"
STOP = set(
    """a an the of to and in for on with at by from as is was be or that this it its
    are were been being have has had do does did not no nor but if then so than into
    over after before between through during without within under about against among
    each every other more most such own same both few many much very can will just
    also only once here there when where why how what which who whom whose any all
    shall may must upon their them they our we you his her him she he""".split()
)


class HTMLText(HTMLParser):
    BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "tr", "li", "br", "hr", "blockquote"}
    SKIP = {"script", "style", "nav", "noscript", "svg", "footer", "header"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        if tag in {"p", "div", "h1", "h2", "h3", "li"}:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

    def text(self) -> str:
        t = "".join(self.out)
        t = t.replace("\xa0", " ")
        t = re.sub(r"[ \t]+", " ", t)
        t = re.sub(r" *\n *", "\n", t)
        t = re.sub(r"\n{3,}", "\n\n", t)
        return t.strip()


def html_text(html: str) -> str:
    p = HTMLText()
    try:
        p.feed(html)
        p.close()
    except Exception:
        pass
    return p.text()


def fetch(url: str, timeout: int = 30) -> str:
    req = Request(url, headers={"User-Agent": UA, "Accept": "text/html,text/plain"})
    with urlopen(req, timeout=timeout) as res:
        raw = res.read()
    for enc in ("utf-8", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def try_fetch(url: str) -> str | None:
    try:
        return fetch(url)
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        print(f"  skip {url} ({exc})", flush=True)
        return None


def stem(word: str) -> str:
    w = word.lower()
    if len(w) <= 3:
        return w
    w = re.sub(r"'s$", "", w)
    w = re.sub(r"ies$", "y", w)
    if w.endswith("sses"):
        w = w[:-2]
    elif w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    w = re.sub(r"(ing|ed|ly)$", "", w)
    w = re.sub(r"tion$", "t", w)
    return w or word.lower()


def search_blob(*parts: str) -> str:
    blob = " ".join(p for p in parts if p)
    words = re.findall(r"[a-z0-9]+", blob.lower())
    return " ".join(stem(w) for w in words if w not in STOP and len(w) > 1)


def first_sentence(text: str, limit: int = 160) -> str:
    t = re.sub(r"\s+", " ", text).strip()
    t = re.sub(r" +,", ",", t)
    if not t:
        return ""
    t = re.sub(
        r"^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\s+"
        r"(May|June|July|August|September)\s+\d{1,2},?\s*1787\.?\s*",
        "",
        t,
        flags=re.I,
    ).strip() or t
    m = re.search(
        r"(.+?(?<!\bMr)(?<!\bMR)(?<!\bMrs)(?<!\bMs)(?<!\bDr)(?<!\bDocr)(?<!\bGen)(?<!\bCol)(?<!\bSt)(?<!\bMassts)(?<!\bMessrs)[.!?])(?:\s|$)",
        t + " ",
    )
    s = m.group(1) if m else t
    if len(s) > limit:
        s = s[: limit - 1].rsplit(" ", 1)[0] + "…"
    return s


AVALON_NAV_RE = re.compile(
    r"Avalon Home\s+Document\s*Collections\s+Ancient\s+4000bce[\s\S]*?21st Century\s+2000\s*-?\s*(?:©\s*2008)?",
    re.I,
)
NARA_CUTS = (
    "Read a Transcript in Spanish",
    "How can I visit",
    "Shop the National Archives",
    "Shop the Archives",
    "NationalArchivesStore",
    "This page was last reviewed",
    "Back to Main",
    "Back to Constitution Main Page",
    "For biographies of the non-signing",
    "About the Bill of Rights",
    "Amendments 11-27",
    "On This Page",
    "\nSnippet\n",
    "<footer",
)
AMENDMENT_FALLBACKS = {
    18: (
        "Amendment XVIII\n\n"
        "Passed by Congress December 18, 1917. Ratified January 16, 1919. Repealed by Amendment XXI.\n\n"
        "Section 1. After one year from the ratification of this article the manufacture, sale, or "
        "transportation of intoxicating liquors within, the importation thereof into, or the exportation "
        "thereof from the United States and all territory subject to the jurisdiction thereof for beverage "
        "purposes is hereby prohibited.\n\n"
        "Section 2. The Congress and the several States shall have concurrent power to enforce this article "
        "by appropriate legislation.\n\n"
        "Section 3. This article shall be inoperative unless it shall have been ratified as an amendment to "
        "the Constitution by the legislatures of the several States, as provided in the Constitution, within "
        "seven years from the date of the submission hereof to the States by the Congress."
    ),
    21: (
        "Amendment XXI\n\n"
        "Passed by Congress February 20, 1933. Ratified December 5, 1933.\n\n"
        "Section 1. The eighteenth article of amendment to the Constitution of the United States is hereby repealed.\n\n"
        "Section 2. The transportation or importation into any State, Territory, or possession of the United "
        "States for delivery or use therein of intoxicating liquors, in violation of the laws thereof, is hereby prohibited.\n\n"
        "Section 3. This article shall be inoperative unless it shall have been ratified as an amendment to the "
        "Constitution by conventions in the several States, as provided in the Constitution, within seven years "
        "from the date of the submission hereof to the States by the Congress."
    ),
    26: (
        "Amendment XXVI\n\n"
        "Passed by Congress March 23, 1971. Ratified July 1, 1971.\n\n"
        "Section 1. The right of citizens of the United States, who are eighteen years of age or older, to vote "
        "shall not be denied or abridged by the United States or by any State on account of age.\n\n"
        "Section 2. The Congress shall have power to enforce this article by appropriate legislation."
    ),
}


# Avalon drops the hyphen in these compounds ("wellconstructed Union").
JOINED_COMPOUND_RE = re.compile(
    r"\b(well|self|ill)(appointed|defen[cs]e|preservation|balanced|constructed|established|informed|regulated|timed|humors)\b",
    re.I,
)


def clean_text(text: str) -> str:
    """Strip host chrome that survives HTML extraction."""
    if not text:
        return ""
    t = (
        text.replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\xa0", " ")
        .replace("\u200b", "")
    )
    t = JOINED_COMPOUND_RE.sub(r"\1-\2", t)
    t = re.sub(r'id="mw-content-text"[^>]*>', "", t)
    t = AVALON_NAV_RE.sub("\n", t)
    t = re.sub(r"©\s*2008[\s\S]*$", "", t)
    t = re.sub(r"Lillian Goldman[\s\S]*$", "", t, flags=re.I)
    t = re.sub(r"\n(?:Previous Document\s*)?(?:Contents\s*)?(?:Next Document)\s*", "\n", t, flags=re.I)
    t = re.sub(r"\nMadison Debates Contents\s*", "\n", t, flags=re.I)
    t = re.sub(r"\s*Return to the Text", "", t)
    if re.match(r"Edited and introduced by", t):
        m = re.search(r"\nDocument\n", t)
        if m:
            t = t[m.end() :]
    t = t.lstrip()
    t = re.sub(r"^Document:?\n+", "", t)
    t = re.sub(r"^Source: Herbert J\. Storing.*\n+", "", t)
    t = re.sub(r"^Source: The Complete Anti-Federalist.*\n+", "", t)
    t = re.sub(r"\nSource: The Complete Anti-Federalist[\s\S]*$", "", t)
    fn = re.search(r"\nFootnotes\n", t)
    if fn and fn.start() > 400:
        t = t[: fn.start()]
    obj = t.find("OBJECTIONS TO THIS CONSTITUTION")
    if obj > 0:
        t = t[obj:]
    pd = t.find("This work is in the public domain")
    if pd > 400:
        t = t[:pd]
    if t.startswith("Display Content") or "Digital History ID" in t[:500]:
        m = re.search(r"\nDocument:\s*", t)
        if m:
            t = t[m.end() :]
        t = re.sub(r"\nCopyright \d+ Digital History[\s\S]*$", "", t)
    for needle in NARA_CUTS:
        k = t.find(needle)
        if k > 80:
            t = t[:k]
    t = re.sub(r"^Madison Debates\s*", "", t)
    t = re.sub(r"^(May|June|July|August|September) \d+\s*\n+", "", t)
    t = re.sub(r"\[\s*\]", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r" +,", ",", t)
    t = re.sub(r" *\n *", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def looks_like_chrome(s: str) -> bool:
    low = (s or "").lower()
    if not low.strip():
        return True
    return any(
        x in low
        for x in (
            "avalon home",
            "madison debates",
            "document collections",
            "4000bce",
            "shop the",
        )
    )


def repair_amendment(n: int, body: str) -> str:
    body = clean_text(body)
    fb = AMENDMENT_FALLBACKS.get(n)
    if not fb:
        return body
    low = body.lower()
    if n == 18 and ("section 1" not in low or len(body) < 200):
        return fb
    if n == 21 and "eighteenth article of amendment" not in low:
        return fb
    if n == 26 and "eighteen years of age" not in low:
        return fb
    return body


def clean_doc(doc: dict) -> dict:
    if doc.get("text"):
        doc["text"] = clean_text(doc["text"])
    sub = doc.get("subtitle") or ""
    if sub and ("avalon" in sub.lower() or "document collections" in sub.lower()):
        doc["subtitle"] = ""
    for src in doc.get("sources") or []:
        src["text"] = clean_text(src.get("text") or "")
    if doc.get("sources"):
        doc["text"] = doc["sources"][0]["text"]
    if doc.get("kind") == "amendment":
        n = int(doc["id"].split("-")[1])
        doc["title"] = f"Amendment {n}"
        doc["text"] = repair_amendment(n, doc.get("text") or "")
    if doc.get("kind") == "convention":
        doc["summary"] = first_sentence(doc.get("text") or "", 180)
        if looks_like_chrome(doc["summary"]):
            doc["summary"] = "Notes of the sitting."
    return attach_search(doc)


def slice_between(html: str, start: str, end_pats: list[str]) -> str:
    i = html.find(start)
    if i < 0:
        return html
    j = len(html)
    for pat in end_pats:
        k = html.find(pat, i + len(start))
        if k >= 0:
            j = min(j, k)
    return html[i:j]


def nara_body(html: str, start: str) -> str:
    chunk = slice_between(
        html,
        start,
        [
            "This page was last reviewed",
            'id="page-footer"',
            "last-update",
            "Shop the National Archives",
            "Read a Transcript in Spanish",
        ],
    )
    return clean_text(html_text(chunk))


def fed_author(n: int) -> str:
    if n in (2, 3, 4, 5, 64):
        return "John Jay"
    if n in (18, 19, 20):
        return "Hamilton and Madison"
    if n in (10, 14) or 37 <= n <= 58 or n in (62, 63):
        return "James Madison"
    return "Alexander Hamilton"


def fed_disputed(n: int) -> bool:
    return n in {18, 19, 20} or 49 <= n <= 58 or n in {62, 63}


def parse_fed_date(header: str) -> str | None:
    months = {
        "january": "01",
        "february": "02",
        "march": "03",
        "april": "04",
        "may": "05",
        "june": "06",
        "july": "07",
        "august": "08",
        "september": "09",
        "october": "10",
        "november": "11",
        "december": "12",
    }
    m = re.search(
        r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s*(178[78])",
        header,
        re.I,
    )
    if not m:
        return None
    return f"{m.group(3)}-{months[m.group(1).lower()]}-{int(m.group(2)):02d}"


def parse_federalist(n: int, html: str) -> dict | None:
    chunk = slice_between(html, "<H3>", ["Source:", "© 2008", "Lillian Goldman"])
    if len(chunk) < 80:
        chunk = html
    text = html_text(chunk)
    text = re.sub(r"The Federalist Papers\s*:?\s*No\.?\s*\d+\s*", "", text, count=1, flags=re.I)
    text = re.sub(r"\n?To the People of the State of New York:\s*", "\n\nTo the People of the State of New York:\n\n", text, count=1)
    header = text[:500]
    pub = parse_fed_date(header) or ("1787-10-27" if n == 1 else None)
    title_m = re.search(r"The Federalist Papers\s*:?\s*No\.?\s*\d+", html, re.I)
    h3 = re.search(r"<H3>(.*?)</H3>", html, re.I | re.S)
    title_bits = html_text(h3.group(1)) if h3 else ""
    title_bits = re.sub(r"\s+", " ", title_bits).strip()
    # Drop newspaper line from title; keep the subject line.
    subject = title_bits.split("From ")[0].split("For the ")[0].strip(" .")
    subject = re.sub(r"\s+", " ", subject)
    if not subject or subject.lower().startswith("the federalist"):
        subject = first_sentence(text, 80)
    body_i = text.lower().find("to the people of the state of new york")
    body = text[body_i:] if body_i >= 0 else text
    body = clean_text(body)
    body = re.sub(r"\nPUBLIUS\.?\s*$", "\n\nPUBLIUS.", body.strip())
    if "avalon" in subject.lower() or "document collections" in subject.lower():
        subject = ""
    if len(body) < 200:
        return None
    return {
        "id": f"federalist-{n}",
        "kind": "federalist",
        "title": f"Federalist No. {n}",
        "subtitle": subject,
        "author": fed_author(n),
        "date": pub or f"1787-11-01",
        "source": "Yale Avalon Project",
        "sourceUrl": f"https://avalon.law.yale.edu/18th_century/fed{n:02d}.asp",
        "themes": ["union", "constitution"],
        "summary": FED_SUMMARIES.get(n) or first_sentence(body),
        "disputed": fed_disputed(n),
        "text": body.strip(),
    }


def madison_url(iso: str) -> str:
    if iso in ("1787-05-14", "1787-05-25"):
        return "https://avalon.law.yale.edu/18th_century/debates_514525.asp"
    y, m, d = iso.split("-")
    return f"https://avalon.law.yale.edu/18th_century/debates_{int(m)}{int(d):02d}.asp"


def parse_madison_day(iso: str, html: str) -> str:
    chunk = slice_between(html, "Madison Debates", ["Source:", "© 2008", "Lillian Goldman"])
    text = html_text(chunk if len(chunk) > 80 else html)
    text = re.sub(r"FN\d+", "", text)
    text = re.sub(r"\[\s*FN[^\]]*\]", "", text)
    return clean_text(text)


def split_yates(html: str) -> dict[str, str]:
    text = html_text(slice_between(html, "WEDNESDAY, MAY 30", ["Source:", "© 2008", "Lillian Goldman"]) or html)
    months = {
        "MAY": "05",
        "JUNE": "06",
        "JULY": "07",
        "AUGUST": "08",
        "SEPTEMBER": "09",
    }
    pat = re.compile(
        r"(MONDAY|TUESDAY|WEDNESDAY|THURSDAY|FRIDAY|SATURDAY|SUNDAY),?\s+"
        r"(MAY|JUNE|JULY|AUGUST|SEPTEMBER)\s+(\d{1,2})(?:ST|ND|RD|TH)?[,\s]+1787",
        re.I,
    )
    parts: dict[str, str] = {}
    matches = list(pat.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        iso = f"1787-{months[m.group(2).upper()]}-{int(m.group(3)):02d}"
        parts[iso] = text[m.start() : end].strip()
    return parts


def split_hamilton(html: str) -> dict[str, str]:
    text = html_text(slice_between(html, "NOTES FOR JUNE", ["Source:", "© 2008", "Lillian Goldman"]) or html)
    months = {"JUNE": "06", "JULY": "07", "MAY": "05"}
    pat = re.compile(
        r"(?:NOTES FOR |\[)(MAY|JUNE|JULY)\s+(\d{1,2})(?:\s*(?:AND|,|/|-)\s*(\d{1,2}))?,?\s*1787",
        re.I,
    )
    matches = list(pat.finditer(text))
    parts: dict[str, str] = {}
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        iso = f"1787-{months[m.group(1).upper()]}-{int(m.group(2)):02d}"
        parts[iso] = text[m.start() : end].strip()
    return parts


def parse_anti(raw: str, url: str = "") -> str:
    if url.endswith(".txt") or (raw and "<" not in raw[:200] and "html" not in raw[:200].lower()):
        text = raw.replace("\r\n", "\n").replace("\r", "\n")
        # Drop constitution.org title banners that sit above the letter.
        text = re.sub(r"^\s*_+\s*", "", text)
        return clean_text(text)
    html = raw
    if 'id="mw-content-text"' in html:
        i = html.find('id="mw-content-text"')
        gt = html.find(">", i)
        chunk = html[gt + 1 :] if gt > i else html[i:]
        for end in ('id="catlinks"', "Retrieved from"):
            j = chunk.find(end)
            if j > 0:
                chunk = chunk[:j]
                break
    elif "<article" in html:
        i = html.find("<article")
        j = html.find("</article>", i + 1)
        chunk = html[i:j] if j > i else html
    else:
        chunk = html
    text = html_text(chunk)
    for needle in (
        "Essential Truths",
        "Share this",
        "Citation",
        "Return to",
        "Public domainPublic domain",
        "Retrieved from",
        "Printable Version",
    ):
        k = text.find(needle)
        if k > 400:
            text = text[:k]
    return clean_text(text)


def assign_group(doc: dict) -> dict:
    if doc.get("group"):
        return doc
    kind = doc.get("kind")
    if kind == "charter":
        doc["group"] = "constitution" if doc.get("id") == "constitution" else "before"
    elif kind == "amendment":
        doc["group"] = "amendments"
    elif kind == "federalist":
        doc["group"] = "federalist"
    elif kind == "antifederalist":
        doc["group"] = "antifederalist"
    elif kind in ("convention", "plan"):
        doc["group"] = "convention"
    elif kind == "ratification":
        doc["group"] = "ratification"
    elif kind == "address":
        doc["group"] = "after"
    else:
        doc["group"] = kind or "before"
    return doc


def bake_from_spec(spec: dict, *, kind: str, source_label: str) -> dict | None:
    html = None
    url_used = (spec.get("urls") or [spec.get("sourceUrl")])[0]
    for url in spec.get("urls") or [spec.get("sourceUrl")]:
        if not url:
            continue
        html = try_fetch(url)
        if html and len(html) > 500:
            url_used = url
            break
    if spec.get("kind") in ("charter", "address", "plan") or kind in ("charter", "address", "plan"):
        text = ""
        if html:
            if "avalon.law.yale.edu" in (url_used or ""):
                chunk = slice_between(html, "<body", ["Source:", "© 2008", "Lillian Goldman"]) or html
                text = clean_text(html_text(chunk))
            else:
                text = parse_anti(html, url_used or "")
        if len(text) < 200 and spec.get("summary"):
            text = spec["summary"] + "\n\nFull text was not on the source page at bake time."
        if len(text) < 200:
            print(f"  {spec['id']} no text", flush=True)
            return None
        doc = {
            "id": spec["id"],
            "kind": spec.get("kind") or kind,
            "group": spec.get("group"),
            "title": spec["title"],
            "author": spec["author"],
            "date": spec["date"],
            "source": spec.get("source") or source_label,
            "sourceUrl": url_used,
            "themes": spec.get("themes") or [],
            "summary": spec.get("summary") or first_sentence(text),
            "text": text,
        }
        if spec.get("series"):
            doc["series"] = spec["series"]
        return doc

    text = parse_anti(html, url_used or "") if html else ""
    if len(text) < 200:
        print(f"  {spec['id']} no text", flush=True)
        text = (spec.get("summary") or spec["title"]) + "\n\nFull text was not on the source page at bake time."
    summary = spec.get("summary") or first_sentence(text)
    doc = {
        "id": spec["id"],
        "kind": kind,
        "group": spec.get("group"),
        "title": spec["title"],
        "author": spec["author"],
        "date": spec["date"],
        "source": source_label,
        "sourceUrl": url_used,
        "themes": spec.get("themes") or [],
        "summary": summary,
        "text": text,
    }
    if spec.get("series"):
        doc["series"] = spec["series"]
    return doc


def amendment_docs(html: str, kind_label: str, source_url: str) -> list[dict]:
    text = html_text(html)
    # Prefer the enrolled amendment block; NARA pages bury "AMENDMENT" in chrome too.
    start = re.search(
        r"(?im)^(?:AMENDMENT|Amendment)\s+(I|1|XI|11)\b\.?\s*$",
        text,
    )
    if start:
        text = text[start.start() :]
    else:
        # Fallback for denser markup that lost line breaks.
        m = re.search(r"(?i)(?:AMENDMENT|Amendment)\s+(I|XI)\b", text)
        if m:
            text = text[m.start() :]
    for needle in NARA_CUTS:
        k = text.find(needle)
        if k > 80:
            text = text[:k]
    numeral = "XXVII|XXVI|XXV|XXIV|XXIII|XXII|XXI|XX|XIX|XVIII|XVII|XVI|XV|XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I"
    pat = re.compile(rf"(?im)^(?:AMENDMENT|Amendment)\s+({numeral}|\d+)\.?\s*$")
    matches = list(pat.finditer(text))
    docs = []
    roman = {
        "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8,
        "IX": 9, "X": 10, "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15,
        "XVI": 16, "XVII": 17, "XVIII": 18, "XIX": 19, "XX": 20, "XXI": 21,
        "XXII": 22, "XXIII": 23, "XXIV": 24, "XXV": 25, "XXVI": 26, "XXVII": 27,
    }
    dates = {
        1: "1791-12-15", 2: "1791-12-15", 3: "1791-12-15", 4: "1791-12-15",
        5: "1791-12-15", 6: "1791-12-15", 7: "1791-12-15", 8: "1791-12-15",
        9: "1791-12-15", 10: "1791-12-15", 11: "1795-02-07", 12: "1804-06-15",
        13: "1865-12-06", 14: "1868-07-09", 15: "1870-02-03", 16: "1913-02-03",
        17: "1913-04-08", 18: "1919-01-16", 19: "1920-08-18", 20: "1933-01-23",
        21: "1933-12-05", 22: "1951-02-27", 23: "1961-03-29", 24: "1964-01-23",
        25: "1967-02-10", 26: "1971-07-01", 27: "1992-05-07",
    }
    summaries = {
        1: "Speech, press, religion, assembly, and petition.",
        2: "The right of the people to keep and bear arms.",
        3: "No peacetime quartering of soldiers in houses without consent.",
        4: "No unreasonable searches or seizures.",
        5: "Grand jury, double jeopardy, self-incrimination, due process, takings.",
        6: "Speedy public trial, counsel, confrontation, jury in criminal cases.",
        7: "Jury trial in common-law civil suits.",
        8: "No excessive bail or fines, no cruel and unusual punishment.",
        9: "Listing rights does not deny others retained by the people.",
        10: "Powers not delegated are reserved to the states or the people.",
        11: "States are shielded from certain suits in federal court.",
        12: "Separate electoral votes for president and vice president.",
        13: "Abolishes slavery and involuntary servitude.",
        14: "Citizenship, due process, and equal protection against the states.",
        15: "The right to vote cannot be denied on account of race.",
        16: "Congress may tax incomes without apportionment.",
        17: "Senators elected by the people of each state.",
        18: "Prohibition of intoxicating liquors.",
        19: "The right to vote cannot be denied on account of sex.",
        20: "Moves the start of presidential and congressional terms (the lame-duck amendment).",
        21: "Repeals the Eighteenth Amendment.",
        22: "Two-term limit for the president.",
        23: "Electoral votes for the District of Columbia.",
        24: "Bans the poll tax in federal elections.",
        25: "Presidential succession and disability.",
        26: "The right to vote at age eighteen.",
        27: "A congressional pay change takes effect after the next election.",
    }
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        label = m.group(1).upper()
        n = roman.get(label) or (int(label) if label.isdigit() else None)
        if not n:
            continue
        body = repair_amendment(n, text[m.start() : end])
        if len(body) < 80:
            continue
        docs.append(
            {
                "id": f"amendment-{n:02d}",
                "kind": "amendment",
                "title": f"Amendment {n}",
                "author": "Congress and the states",
                "date": dates.get(n, "1791-12-15"),
                "source": "National Archives",
                "sourceUrl": source_url,
                "themes": ["amendments", "rights"] if n <= 10 else ["amendments"],
                "summary": summaries.get(n, first_sentence(body)),
                "text": body,
                "clauseId": f"amdt-{n}",
            }
        )
    best: dict[int, dict] = {}
    for doc in docs:
        n = int(doc["id"].split("-")[1])
        if n not in best or len(doc["text"]) > len(best[n]["text"]):
            best[n] = doc
    return [best[n] for n in sorted(best)]


def attach_search(doc: dict) -> dict:
    bits = [
        doc.get("title", ""),
        doc.get("subtitle", ""),
        doc.get("author", ""),
        doc.get("series", ""),
        doc.get("summary", ""),
        " ".join(doc.get("themes") or []),
        (doc.get("text") or "")[:6000],
    ]
    for src in doc.get("sources") or []:
        bits.append(src.get("text") or "")
    doc["search"] = search_blob(*bits)
    return doc


def bake_charters() -> list[dict]:
    docs = []
    print("charters", flush=True)
    decl = try_fetch("https://www.archives.gov/founding-docs/declaration-transcript")
    if decl:
        text = nara_body(decl, "In Congress, July 4, 1776")
        docs.append(
            {
                "id": "declaration",
                "kind": "charter",
                "title": "Declaration of Independence",
                "author": "Committee of Five; Jefferson draft",
                "date": "1776-07-04",
                "source": "National Archives",
                "sourceUrl": "https://www.archives.gov/founding-docs/declaration-transcript",
                "group": "before",
                "themes": ["independence", "rights", "equality"],
                "summary": "The colonies declare themselves free of Britain, and name the grounds.",
                "text": text,
            }
        )
    arts = try_fetch("https://avalon.law.yale.edu/18th_century/artconf.asp")
    if arts:
        text = html_text(slice_between(arts, "To all to whom", ["Source:", "© 2008"]) or arts)
        docs.append(
            {
                "id": "articles",
                "kind": "charter",
                "group": "before",
                "title": "Articles of Confederation",
                "author": "Continental Congress",
                "date": "1781-03-01",
                "source": "Yale Avalon Project",
                "sourceUrl": "https://avalon.law.yale.edu/18th_century/artconf.asp",
                "themes": ["confederation", "states", "union"],
                "summary": "A firm league of friendship: each state keeps its sovereignty, freedom, and independence.",
                "text": text,
            }
        )
    const = try_fetch("https://www.archives.gov/founding-docs/constitution-transcript")
    if const:
        text = nara_body(const, "We the People")
        clauses = []
        for cid, hook in CLAUSE_HOOKS:
            i = text.find(hook)
            if i >= 0:
                snippet = text[i : i + 280].split("\n\n")[0]
                clauses.append({"id": cid, "text": snippet.strip()})
        docs.append(
            {
                "id": "constitution",
                "kind": "charter",
                "group": "constitution",
                "title": "Constitution of the United States",
                "author": "Federal Convention",
                "date": "1787-09-17",
                "source": "National Archives",
                "sourceUrl": "https://www.archives.gov/founding-docs/constitution-transcript",
                "themes": ["constitution", "union"],
                "summary": "Seven articles. Signed September 17, 1787. Takes effect among nine ratifying states.",
                "text": text,
                "clauses": clauses,
            }
        )
    bor = try_fetch("https://www.archives.gov/founding-docs/bill-of-rights-transcript")
    if bor:
        docs.extend(
            amendment_docs(
                bor, "amendment", "https://www.archives.gov/founding-docs/bill-of-rights-transcript"
            )
        )
    later = try_fetch("https://www.archives.gov/founding-docs/amendments-11-27")
    if later:
        docs.extend(
            amendment_docs(
                later, "amendment", "https://www.archives.gov/founding-docs/amendments-11-27"
            )
        )
    return docs


def bake_federalist() -> list[dict]:
    print("federalist 1–85", flush=True)
    docs = []

    def one(n: int):
        url = f"https://avalon.law.yale.edu/18th_century/fed{n:02d}.asp"
        html = try_fetch(url)
        if not html:
            return None
        return parse_federalist(n, html)

    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(one, n): n for n in range(1, 86)}
        for fut in as_completed(futs):
            n = futs[fut]
            try:
                doc = fut.result()
            except Exception as exc:
                print(f"  federalist {n} fail {exc}", flush=True)
                continue
            if doc:
                docs.append(doc)
            else:
                print(f"  federalist {n} empty", flush=True)
    docs.sort(key=lambda d: int(d["id"].split("-")[1]))
    print(f"  got {len(docs)}", flush=True)
    return docs


def bake_extra_charters() -> list[dict]:
    print("extra charters", flush=True)
    docs = []
    for spec in EXTRA_CHARTERS:
        doc = bake_from_spec(spec, kind="charter", source_label=spec.get("source") or "Public domain")
        if doc:
            docs.append(doc)
    return docs


def bake_plans() -> list[dict]:
    print("convention plans", flush=True)
    docs = []
    for spec in CONVENTION_PLANS:
        doc = bake_from_spec(spec, kind="plan", source_label="Yale Avalon Project")
        if doc:
            docs.append(doc)
    return docs


def bake_anti() -> list[dict]:
    print(f"anti-federalist ({len(ANTI_SOURCES)} letters)", flush=True)
    docs = []

    def one(spec: dict):
        return bake_from_spec(
            spec,
            kind="antifederalist",
            source_label="constitution.org / Teaching American History",
        )

    with ThreadPoolExecutor(max_workers=10) as pool:
        futs = {pool.submit(one, spec): spec["id"] for spec in ANTI_SOURCES}
        for fut in as_completed(futs):
            sid = futs[fut]
            try:
                doc = fut.result()
            except Exception as exc:
                print(f"  {sid} fail {exc}", flush=True)
                continue
            if doc:
                docs.append(doc)
    docs.sort(key=lambda d: (d.get("date") or "", d.get("id") or ""))
    print(f"  got {len(docs)}", flush=True)
    return docs


def bake_ratification() -> list[dict]:
    print("ratification", flush=True)
    docs = []
    for slug, state, iso, page, summary in RATIFICATION_INSTRUMENTS:
        url = f"https://avalon.law.yale.edu/18th_century/{page}"
        html = try_fetch(url)
        text = ""
        if html:
            chunk = slice_between(html, "<body", ["Source:", "© 2008", "Lillian Goldman"]) or html
            text = clean_text(html_text(chunk))
        if len(text) < 80:
            print(f"  ratify-{slug} no text", flush=True)
            text = summary
        docs.append(
            {
                "id": f"ratify-{slug}",
                "kind": "ratification",
                "group": "ratification",
                "series": "State ratifications",
                "title": f"Ratification by {state}",
                "author": state,
                "date": iso,
                "source": "Yale Avalon Project",
                "sourceUrl": url,
                "themes": ["ratification"],
                "summary": summary,
                "text": text,
            }
        )
    for spec in RATIFICATION_DEBATES:
        doc = bake_from_spec(
            {**spec, "group": "ratification", "kind": "ratification"},
            kind="ratification",
            source_label="Teaching American History / Avalon",
        )
        if doc:
            docs.append(doc)
    return docs


def bake_after() -> list[dict]:
    print("after ratification", flush=True)
    docs = []
    for spec in AFTER_DOCS:
        doc = bake_from_spec(spec, kind="address", source_label=spec.get("source") or "Yale Avalon Project")
        if doc:
            docs.append(doc)
    return docs


def bake_convention() -> list[dict]:
    print("convention notes", flush=True)
    yates_html = try_fetch("https://avalon.law.yale.edu/18th_century/yates.asp")
    yates = split_yates(yates_html) if yates_html else {}
    ham_html = try_fetch("https://avalon.law.yale.edu/18th_century/const05.asp")
    ham = split_hamilton(ham_html) if ham_html else {}
    print(f"  yates days {len(yates)} hamilton days {len(ham)}", flush=True)

    madison: dict[str, str] = {}

    def one(iso: str):
        html = try_fetch(madison_url(iso))
        if not html:
            return iso, ""
        return iso, parse_madison_day(iso, html)

    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(one, iso) for iso in MADISON_DAYS]
        for fut in as_completed(futs):
            iso, text = fut.result()
            if text:
                madison[iso] = text
    print(f"  madison days {len(madison)}", flush=True)

    days = sorted(set(MADISON_DAYS) | set(yates) | set(ham))
    docs = []
    for iso in days:
        sources = []
        if madison.get(iso):
            sources.append({"author": "James Madison", "text": madison[iso]})
        if yates.get(iso):
            sources.append({"author": "Robert Yates", "text": yates[iso]})
        if ham.get(iso):
            sources.append({"author": "Alexander Hamilton", "text": ham[iso]})
        if not sources:
            continue
        authors = ", ".join(s["author"].split()[-1] for s in sources)
        lead = sources[0]["text"]
        docs.append(
            {
                "id": f"convention-{iso}",
                "kind": "convention",
                "title": f"Convention, {date.fromisoformat(iso).strftime('%B %-d, %Y')}",
                "author": authors,
                "date": iso,
                "source": "Yale Avalon Project",
                "sourceUrl": madison_url(iso),
                "group": "convention",
                "themes": ["convention"],
                "summary": first_sentence(lead, 180),
                "sources": sources,
                "text": lead,
            }
        )
    return docs


def slim_doc(doc: dict) -> dict:
    """Drop top-level text when it only repeats the first source."""
    srcs = doc.get("sources") or []
    if srcs and doc.get("text") and srcs[0].get("text") == doc["text"]:
        doc = dict(doc)
        del doc["text"]
    return doc


def write_json(name: str, payload) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    path = DATA / name
    if name == "documents.json":
        payload = dict(payload)
        payload["documents"] = [slim_doc(d) for d in payload["documents"]]
        body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    else:
        body = json.dumps(payload, indent=2, ensure_ascii=False)
    path.write_text(body + "\n", encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}", flush=True)


def clean_only() -> int:
    path = DATA / "documents.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    docs = [assign_group(clean_doc(d)) for d in payload["documents"]]
    payload["documents"] = docs
    payload.setdefault("meta", {})
    payload["meta"]["n"] = len(docs)
    payload["meta"]["groups"] = GROUP_ORDER
    payload["meta"]["groupLabels"] = GROUP_LABELS
    payload["meta"]["antiSeries"] = ANTI_SERIES_ORDER
    write_json("documents.json", payload)
    print(f"cleaned {len(docs)} documents", flush=True)
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ("--clean-only", "clean"):
        return clean_only()
    t0 = time.time()
    docs: list[dict] = []
    docs.extend(bake_charters())
    docs.extend(bake_extra_charters())
    docs.extend(bake_plans())
    docs.extend(bake_federalist())
    docs.extend(bake_anti())
    docs.extend(bake_convention())
    docs.extend(bake_ratification())
    docs.extend(bake_after())
    docs = [assign_group(clean_doc(d)) for d in docs]

    def sort_key(d: dict):
        g = d.get("group") or ""
        gi = GROUP_ORDER.index(g) if g in GROUP_ORDER else 99
        if g == "federalist":
            return (gi, int(d["id"].split("-")[1]))
        if g == "amendments":
            return (gi, int(d["id"].split("-")[1]))
        return (gi, d.get("date") or "", d.get("series") or "", d.get("id") or "")

    docs.sort(key=sort_key)
    write_json(
        "documents.json",
        {
            "meta": {
                "baked": date.today().isoformat(),
                "n": len(docs),
                "kinds": sorted({d["kind"] for d in docs}),
                "groups": GROUP_ORDER,
                "groupLabels": GROUP_LABELS,
                "antiSeries": ANTI_SERIES_ORDER,
            },
            "documents": docs,
        },
    )
    write_json("faq.json", {"items": FAQ})
    write_json("then-now.json", {"items": sorted(THEN_NOW, key=lambda x: (x["year"], x["case"]))})
    write_json(
        "glossary.json",
        {"items": [{"id": re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-"), "term": t, "def": d} for t, d in GLOSSARY]},
    )
    write_json("who.json", build_who())
    print(f"done {len(docs)} documents in {time.time() - t0:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
