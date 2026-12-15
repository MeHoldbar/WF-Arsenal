#!/usr/bin/env python3
"""Writes resurgence.json: the current Prime Resurgence rotation (Varzia, Maroo's Bazaar).
Runs on GitHub (see .github/workflows/resurgence.yml). Needs no packages.
It only copies what the game's world state says: when the rotation started, when it ends, and every name Varzia sells.
The site turns those names into items, parts and relics, so nothing about the checklist is decided here.
If the source cannot be reached or looks wrong, the old file is left alone (the site then shows a note instead of a date)."""
import json, os, sys, time, urllib.request

URL = "https://api.warframestat.us/pc/vaultTrader?language=en"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resurgence.json")

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "WF-Arsenal-resurgence-bot"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def ms(v):
    """ISO text or milliseconds -> milliseconds since 1970, 0 when unreadable."""
    if isinstance(v, (int, float)):
        return int(v)
    try:
        return int(time.mktime(time.strptime(str(v)[:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone) * 1000
    except Exception:
        return 0

def main():
    try:
        j = get(URL)
    except Exception as e:
        print("source unreachable, keeping the old file:", e)
        return 0
    if isinstance(j, list):
        j = j[0] if j else {}
    inv = j.get("inventory") or []
    names = []
    for x in inv:
        t = x if isinstance(x, str) else (x.get("item") or x.get("name") or x.get("uniqueName") or "")
        if t and t not in names:
            names.append(t)
    end, start = ms(j.get("expiry")), ms(j.get("activation"))
    if not names or end <= time.time() * 1000:
        print("no active rotation in the source, keeping the old file")
        return 0
    data = {"since": start or None, "end": end, "items": names}
    new = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    old = open(OUT, encoding="utf8").read() if os.path.exists(OUT) else ""
    if new != old:
        open(OUT, "w", encoding="utf8").write(new)
        print("resurgence.json updated:", len(names), "names, ends", end)
    return 0

if __name__ == "__main__":
    sys.exit(main())
