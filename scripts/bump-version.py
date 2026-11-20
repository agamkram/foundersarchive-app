#!/usr/bin/env python3
"""Keep the ?v= query on app.js and styles.css identical everywhere.

    python3 scripts/bump-version.py --check
    python3 scripts/bump-version.py js
    python3 scripts/bump-version.py css
    python3 scripts/bump-version.py both
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["index.html", "about.html", "sw.js"]
ASSETS = {"js": "app.js", "css": "styles.css"}


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as handle:
        return handle.read()


def write(name, text):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as handle:
        handle.write(text)


def pattern(asset):
    return re.compile(re.escape(asset) + r"\?v=(\d+)")


def versions(asset):
    found = {}
    for name in FILES:
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        hits = pattern(asset).findall(read(name))
        if hits:
            found[name] = sorted(set(int(h) for h in hits))
    return found


def check():
    ok = True
    for key, asset in sorted(ASSETS.items()):
        found = versions(asset)
        if not found:
            print(f"{asset}: not referenced anywhere")
            ok = False
            continue
        every = sorted({v for vs in found.values() for v in vs})
        if len(every) == 1:
            print(f"{asset}: v{every[0]} in {', '.join(sorted(found))}")
        else:
            ok = False
            print(f"{asset}: MISMATCH")
            for name in sorted(found):
                print(f"    {name}: {', '.join('v' + str(v) for v in found[name])}")
    return 0 if ok else 1


def bump(keys):
    for key in keys:
        asset = ASSETS[key]
        found = versions(asset)
        if not found:
            print(f"{asset}: not referenced anywhere")
            return 1
        nxt = max(v for vs in found.values() for v in vs) + 1
        for name in FILES:
            path = os.path.join(ROOT, name)
            if not os.path.exists(path):
                continue
            text = read(name)
            fresh = pattern(asset).sub(f"{asset}?v={nxt}", text)
            if fresh != text:
                write(name, fresh)
        print(f"{asset}: v{nxt}")
    return 0


def main(argv):
    arg = argv[1] if len(argv) > 1 else "--check"
    if arg == "--check":
        return check()
    if arg == "both":
        return bump(["css", "js"])
    if arg in ASSETS:
        return bump([arg])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
