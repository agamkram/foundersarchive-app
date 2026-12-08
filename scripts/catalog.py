"""Source catalog for the expanded bake: groups, charters, anti series, ratification."""

from __future__ import annotations

GROUP_ORDER = [
    "before",
    "constitution",
    "convention",
    "federalist",
    "antifederalist",
    "ratification",
    "amendments",
    "after",
]

GROUP_LABELS = {
    "before": "Before the Constitution",
    "constitution": "The Constitution",
    "convention": "Philadelphia Convention",
    "federalist": "The Federalist",
    "antifederalist": "The Anti-Federalist",
    "ratification": "Ratification",
    "amendments": "Amendments",
    "after": "After ratification",
}

ROMAN = {
    1: "I",
    2: "II",
    3: "III",
    4: "IV",
    5: "V",
    6: "VI",
    7: "VII",
    8: "VIII",
    9: "IX",
    10: "X",
    11: "XI",
    12: "XII",
    13: "XIII",
    14: "XIV",
    15: "XV",
    16: "XVI",
    17: "XVII",
    18: "XVIII",
    19: "XIX",
}

AFP = "https://constitution.org/1-Constitution/afp"
TAH = "https://teachingamericanhistory.org/document"
AVALON = "https://avalon.law.yale.edu/18th_century"

# Extra founding texts beyond Declaration / Articles / Constitution.
EXTRA_CHARTERS = [
    {
        "id": "virginia-declaration",
        "kind": "charter",
        "group": "before",
        "title": "Virginia Declaration of Rights",
        "author": "George Mason; Virginia Convention",
        "date": "1776-06-12",
        "source": "Yale Avalon Project",
        "sourceUrl": f"{AVALON}/virginia.asp",
        "themes": ["rights", "states"],
        "summary": "A state bill of rights written before the Declaration of Independence. Much of the later federal Bill of Rights echoes it.",
        "urls": [f"{AVALON}/virginia.asp", f"{TAH}/virginia-declaration-of-rights/"],
    },
    {
        "id": "massachusetts-constitution",
        "kind": "charter",
        "group": "before",
        "title": "Constitution of Massachusetts",
        "author": "John Adams draft; Massachusetts",
        "date": "1780-10-25",
        "source": "Teaching American History",
        "sourceUrl": f"{TAH}/massachusetts-constitution/",
        "themes": ["rights", "states", "constitution"],
        "summary": "The oldest written constitution still in force. Its Declaration of Rights shaped later American rights language.",
        "urls": [f"{TAH}/massachusetts-constitution/"],
    },
    {
        "id": "northwest-ordinance",
        "kind": "charter",
        "group": "before",
        "title": "Northwest Ordinance",
        "author": "Confederation Congress",
        "date": "1787-07-13",
        "source": "Yale Avalon Project",
        "sourceUrl": f"{AVALON}/nworder.asp",
        "themes": ["territory", "rights", "slavery"],
        "summary": "How new states enter the Union as equals. Bans slavery in the Northwest Territory and protects religion, habeas corpus, and contracts.",
        "urls": [f"{AVALON}/nworder.asp", f"{TAH}/northwest-ordinance/"],
    },
]

CONVENTION_PLANS = [
    {
        "id": "virginia-plan",
        "kind": "plan",
        "group": "convention",
        "title": "Virginia Plan",
        "author": "Edmund Randolph (for the Virginia delegation)",
        "date": "1787-05-29",
        "source": "Yale Avalon Project",
        "sourceUrl": f"{AVALON}/vatexta.asp",
        "themes": ["convention", "representation"],
        "summary": "A strong national government with a two-house legislature based on population. The Convention’s starting point.",
        "urls": [f"{AVALON}/vatexta.asp"],
    },
    {
        "id": "new-jersey-plan",
        "kind": "plan",
        "group": "convention",
        "title": "New Jersey Plan",
        "author": "William Paterson",
        "date": "1787-06-15",
        "source": "Yale Avalon Project",
        "sourceUrl": f"{AVALON}/patexta.asp",
        "themes": ["convention", "states"],
        "summary": "Keep a single house with one vote per state, and add limited new powers. The small-state answer to Virginia.",
        "urls": [f"{AVALON}/patexta.asp"],
    },
    {
        "id": "hamilton-plan",
        "kind": "plan",
        "group": "convention",
        "title": "Hamilton Plan",
        "author": "Alexander Hamilton",
        "date": "1787-06-18",
        "source": "Yale Avalon Project",
        "sourceUrl": f"{AVALON}/hamtexta.asp",
        "themes": ["convention", "executive"],
        "summary": "Hamilton’s sketch: a strong executive and senate serving during good behavior. Not adopted; it shows how far some wanted to go.",
        "urls": [f"{AVALON}/hamtexta.asp"],
    },
]

# Formal ratification instruments (Avalon).
RATIFICATION_INSTRUMENTS = [
    ("delaware", "Delaware", "1787-12-07", "ratde.asp", "1st to ratify, unanimously."),
    ("pennsylvania", "Pennsylvania", "1787-12-12", "ratpa.asp", "2nd. A close fight; the minority published a dissent."),
    ("new-jersey", "New Jersey", "1787-12-18", "ratnj.asp", "3rd, unanimously."),
    ("georgia", "Georgia", "1788-01-02", "ratga.asp", "4th, unanimously."),
    ("connecticut", "Connecticut", "1788-01-09", "ratct.asp", "5th."),
    ("massachusetts", "Massachusetts", "1788-02-06", "ratma.asp", "6th. Close vote; recommendatory amendments attached."),
    ("maryland", "Maryland", "1788-04-28", "ratme.asp", "7th."),
    ("south-carolina", "South Carolina", "1788-05-23", "ratsc.asp", "8th."),
    ("new-hampshire", "New Hampshire", "1788-06-21", "ratnh.asp", "9th — the Constitution takes effect among the ratifying states."),
    ("virginia", "Virginia", "1788-06-25", "ratva.asp", "10th. Narrow win after a long convention fight."),
    ("new-york", "New York", "1788-07-26", "ratny.asp", "11th. Narrow win; circular letter calling for amendments."),
    ("north-carolina", "North Carolina", "1789-11-21", "ratnc.asp", "12th. First refused, then ratified after the Bill of Rights was proposed."),
    ("rhode-island", "Rhode Island", "1790-05-29", "ratri.asp", "13th. Last of the original thirteen."),
]

RATIFICATION_DEBATES = [
    {
        "id": "henry-virginia-1788",
        "title": "Patrick Henry in the Virginia Ratifying Convention",
        "author": "Patrick Henry",
        "date": "1788-06-05",
        "series": "Debate",
        "themes": ["ratification", "rights", "consolidation"],
        "summary": "Henry opens against the plan: a consolidated government, and no bill of rights.",
        "urls": [f"{TAH}/patrick-henry-virginia-ratifying-convention-va/"],
    },
    {
        "id": "smith-new-york-1788",
        "title": "Melancton Smith in the New York Ratifying Convention",
        "author": "Melancton Smith",
        "date": "1788-06-21",
        "series": "Debate",
        "themes": ["ratification", "representation"],
        "summary": "Smith presses the Anti-Federalist case on representation and distance from the people — then later helps secure a yes vote with amendments.",
        "urls": [f"{TAH}/melancton-smith-new-york-ratifying-convention/"],
    },
    {
        "id": "pennsylvania-minority",
        "title": "Address and Reasons of Dissent of the Minority of the Pennsylvania Convention",
        "author": "Pennsylvania minority (Centinel circle)",
        "date": "1787-12-18",
        "series": "Debate",
        "themes": ["rights", "ratification", "representation"],
        "summary": "The losing side in Pennsylvania states why the plan should have been amended before it was adopted.",
        "urls": [f"{TAH}/the-address-and-reasons-of-dissent-of-the-minority/", f"{AFP}/penn_min.txt"],
    },
]

AFTER_DOCS = [
    {
        "id": "washington-farewell",
        "kind": "address",
        "group": "after",
        "title": "Washington’s Farewell Address",
        "author": "George Washington",
        "date": "1796-09-19",
        "source": "Yale Avalon Project",
        "sourceUrl": f"{AVALON}/washing.asp",
        "themes": ["union", "parties", "foreign"],
        "summary": "Washington leaves office warning against party spirit, sectional splits, and permanent foreign alliances.",
        "urls": [f"{AVALON}/washing.asp"],
    },
]


def _letter(
    *,
    series: str,
    n: int,
    author: str,
    date: str,
    themes: list[str],
    summary: str,
    urls: list[str],
    slug: str | None = None,
) -> dict:
    roman = ROMAN[n]
    slug = slug or f"{series.lower().replace(' ', '-')}-{roman.lower()}"
    return {
        "id": slug,
        "title": f"{series} {roman}",
        "author": author,
        "date": date,
        "series": series,
        "themes": themes,
        "summary": summary,
        "urls": urls,
    }


def build_anti_sources() -> list[dict]:
    docs: list[dict] = []

    brutus_dates = {
        1: "1787-10-18",
        2: "1787-11-01",
        3: "1787-11-15",
        4: "1787-11-29",
        5: "1787-12-13",
        6: "1787-12-27",
        7: "1788-01-03",
        8: "1788-01-10",
        9: "1788-01-17",
        10: "1788-01-24",
        11: "1788-01-31",
        12: "1788-02-07",
        13: "1788-02-14",
        14: "1788-02-28",
        15: "1788-03-20",
        16: "1788-04-10",
    }
    brutus_sum = {
        1: "A continent is too large for a free republic; necessary-and-proper and supremacy swallow the states.",
        2: "Without a bill of rights, the plan leaves liberty to implication.",
        8: "A standing army in peacetime is a classic threat to liberty.",
        11: "Life-tenured federal judges will enlarge their own power, with no appeal to the people.",
        15: "Judges will be independent of the people and of the states.",
    }
    for n in range(1, 17):
        r = ROMAN[n].lower()
        docs.append(
            _letter(
                series="Brutus",
                n=n,
                author="Brutus (often attributed to Robert Yates)",
                date=brutus_dates[n],
                themes=["republic", "consolidation", "judiciary"] if n >= 11 else ["republic", "consolidation"],
                summary=brutus_sum.get(n, ""),
                urls=[
                    f"{AFP}/brutus{n:02d}.txt",
                    f"{TAH}/brutus-{r}/",
                ],
            )
        )

    fedfar_dates = {
        1: "1787-10-08",
        2: "1787-10-09",
        3: "1787-10-10",
        4: "1787-10-12",
        5: "1787-10-13",
        6: "1787-12-25",
        7: "1787-12-31",
        8: "1788-01-03",
        9: "1788-01-04",
        10: "1788-01-07",
        11: "1788-01-10",
        12: "1788-01-12",
        13: "1788-01-14",
        14: "1788-01-17",
        15: "1788-01-18",
        16: "1788-01-20",
        17: "1788-01-23",
        18: "1788-01-25",
    }
    fedfar_sum = {
        1: "The plan consolidates the states; representation is too thin; a bill of rights is wanting.",
        3: "On taxation, representation, and the difficulty of controlling a distant government.",
    }
    for n in range(1, 19):
        r = ROMAN[n].lower()
        docs.append(
            _letter(
                series="Federal Farmer",
                n=n,
                author="Federal Farmer (attributed to Melancton Smith or Richard Henry Lee)",
                date=fedfar_dates[n],
                themes=["consolidation", "representation", "rights"],
                summary=fedfar_sum.get(n, ""),
                urls=[
                    f"{AFP}/fedfar{n:02d}.txt",
                    f"{TAH}/federal-farmer-{r}/",
                ],
            )
        )

    cato_dates = {
        1: "1787-09-27",
        2: "1787-10-11",
        3: "1787-10-25",
        4: "1787-11-08",
        5: "1787-11-22",
        6: "1787-12-13",
        7: "1788-01-03",
    }
    cato_sum = {
        1: "Do not rush. The plan is a change of the first importance, and time to read it is not delay.",
        4: "The president’s term, re-eligibility, and powers lean toward monarchy.",
        5: "The executive office tends toward aristocracy or monarchy.",
    }
    cato_urls = {
        1: [f"{AFP}/cato_00.htm", f"{TAH}/cato-i/"],
        2: [f"{TAH}/cato-ii/"],
        3: [f"{TAH}/cato-iii/"],
        4: [f"{TAH}/cato-iv/"],
        5: [f"{AFP}/cato_05.htm", f"{TAH}/cato-v/"],
        6: [f"{TAH}/cato-vi/"],
        7: [f"{AFP}/cato_07.htm", f"{TAH}/cato-vii/"],
    }
    for n in range(1, 8):
        docs.append(
            _letter(
                series="Cato",
                n=n,
                author="Cato (often attributed to George Clinton)",
                date=cato_dates[n],
                themes=["executive", "ratification"] if n >= 4 else ["ratification", "consolidation"],
                summary=cato_sum.get(n, ""),
                urls=cato_urls[n],
            )
        )

    # Centinel dates: first letters are firm; later ones approximate publication order.
    centinel_dates = {
        1: "1787-10-05",
        2: "1787-10-24",
        3: "1787-11-08",
        4: "1787-11-30",
        5: "1787-12-04",
        6: "1787-12-22",
        7: "1787-12-29",
        8: "1788-01-02",
        9: "1788-01-08",
        10: "1788-01-12",
        11: "1788-01-16",
        12: "1788-01-23",
        13: "1788-01-30",
        14: "1788-02-05",
        15: "1788-02-22",
        16: "1788-02-26",
        17: "1788-03-24",
        18: "1788-04-09",
    }
    for n in range(1, 19):
        r = ROMAN[n].lower()
        docs.append(
            _letter(
                series="Centinel",
                n=n,
                author="Centinel (Samuel Bryan)",
                date=centinel_dates[n],
                themes=["rights", "aristocracy", "representation"],
                summary="The plan is an aristocracy in all but name, with no bill of rights." if n == 1 else "",
                urls=[f"{TAH}/centinel-{r}/"],
            )
        )

    agrippa_dates = {
        1: "1787-11-23",
        2: "1787-11-27",
        3: "1787-11-30",
        4: "1787-12-04",
        5: "1787-12-11",
        6: "1787-12-14",
        7: "1787-12-18",
        8: "1787-12-25",
        9: "1787-12-28",
        10: "1788-01-01",
        11: "1788-01-08",
        12: "1788-01-11",
        13: "1788-01-14",
        14: "1788-01-18",
        15: "1788-01-22",
        16: "1788-01-29",
    }
    for n in range(1, 17):
        r = ROMAN[n].lower()
        docs.append(
            _letter(
                series="Agrippa",
                n=n,
                author="Agrippa (often attributed to James Winthrop)",
                date=agrippa_dates[n],
                themes=["commerce", "states"],
                summary="Massachusetts can govern its own trade; a distant Congress will not." if n == 1 else "",
                urls=[f"{TAH}/agrippa-{r}/"],
            )
        )

    dewitt_dates = {1: "1787-10-22", 2: "1787-10-27", 3: "1787-11-05", 4: "1787-11-12"}
    for n in range(1, 5):
        r = ROMAN[n].lower()
        docs.append(
            _letter(
                series="John DeWitt",
                n=n,
                author="John DeWitt",
                date=dewitt_dates[n],
                themes=["rights", "consolidation", "ratification"],
                summary="A Massachusetts Anti-Federalist series on haste, consolidation, and missing rights." if n == 1 else "",
                urls=[f"{TAH}/john-dewitt-{r}/"],
            )
        )

    docs.extend(
        [
            {
                "id": "mason-objections",
                "title": "Objections to This Constitution of Government",
                "author": "George Mason",
                "date": "1787-10-07",
                "series": "Delegates who objected",
                "themes": ["rights", "executive", "judiciary"],
                "summary": "Mason’s reasons for not signing: no bill of rights, a dangerous executive, a hungry judiciary.",
                "urls": [
                    "https://en.wikisource.org/wiki/Objections_to_this_Constitution_of_Government",
                    f"{TAH}/objections-at-the-constitutional-convention/",
                ],
            },
            {
                "id": "gerry-objections",
                "title": "Letter of Elbridge Gerry to the Massachusetts Legislature",
                "author": "Elbridge Gerry",
                "date": "1787-11-03",
                "series": "Delegates who objected",
                "themes": ["rights", "ratification"],
                "summary": "Gerry will not sign: rights are unguarded, and the line between national and state power is not drawn.",
                "urls": [
                    "https://www.digitalhistory.uh.edu/disp_textbook_print.cfm?smtid=3&psid=4519",
                    f"{TAH}/elbridge-gerry/",
                ],
            },
            {
                "id": "luther-martin",
                "title": "Genuine Information",
                "author": "Luther Martin",
                "date": "1787-12-28",
                "series": "Delegates who objected",
                "themes": ["convention", "states", "consolidation"],
                "summary": "Maryland’s attorney general reports what he saw in Philadelphia: a national plan sold as federal.",
                "urls": [
                    f"{TAH}/genuine-information/",
                    f"{TAH}/luther-martins-genuine-information-i/",
                ],
            },
        ]
    )
    return docs


ANTI_SOURCES = build_anti_sources()

ANTI_SERIES_ORDER = [
    "Brutus",
    "Federal Farmer",
    "Cato",
    "Centinel",
    "Agrippa",
    "John DeWitt",
    "Delegates who objected",
]
