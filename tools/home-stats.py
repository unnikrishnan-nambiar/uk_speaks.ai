#!/usr/bin/env python3
"""Print what visitors did on the home page, from GoatCounter.

    python3 tools/home-stats.py            # last 7 days, next to the 7 before
    python3 tools/home-stats.py --days 30

Reads the account code from data-code in index.html. The API key is never kept
in this repo: Claude's cloud environment adds it to requests, and elsewhere you
can set GOATCOUNTER_KEY. The key only needs the "Read statistics" permission.
"""

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
NAMES = ["Hello", "Reel: English", "Reel: PIN", "Reel: WiFi", "Follow button", "See all reels",
         "Septagon", "Which AI should I use", "Claude Master", "Find a guide", "Instagram", "LinkedIn",
         "More about me", "Buy Me a Coffee", "Personal Instagram", "Boat game"]


def get(base, path, start, end, **query):
    query.update(start=start.isoformat(), end=end.isoformat(), limit=100)
    request = urllib.request.Request(f"{base}/api/v0/{path}?{urllib.parse.urlencode(query)}")
    request.add_header("Content-Type", "application/json")
    request.add_header("User-Agent", "home-stats")
    if os.environ.get("GOATCOUNTER_KEY"):
        request.add_header("Authorization", "Bearer " + os.environ["GOATCOUNTER_KEY"])
    with urllib.request.urlopen(request, timeout=30) as reply:
        return json.load(reply)


def period(base, start, end):
    answer = get(base, "stats/hits", start, end)
    if answer.get("more"):
        print("Note: more than 100 pages and events; some are missing below.\n")
    return {h["path"]: h for h in answer["hits"] or []}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--base", help="for tests: another address to read from")
    args = p.parse_args()

    base = args.base
    if not base:
        page = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
        code = re.search(r'stats\.js[^"]*" data-code="([^"]*)"', page)[1]
        if not code:
            sys.exit("Counting is off: data-code in index.html is empty.")
        base = f"https://{code}.goatcounter.com"

    # Whole days in India time, ending last midnight, so both periods are complete.
    end = dt.datetime.now(IST).replace(hour=0, minute=0, second=0, microsecond=0)
    start = end - dt.timedelta(days=args.days)
    second = dt.timedelta(seconds=1)
    try:
        now = period(base, start, end - second)
        before = period(base, start - dt.timedelta(days=args.days), start - second)
        home = now.get("/")
        refs = get(base, f"stats/hits/{home['path_id']}", start, end - second)["refs"] if home else []
    except urllib.error.HTTPError as e:
        sys.exit(f"GoatCounter answered {e.code}: {e.read().decode(errors='replace')[:300]}")

    count = lambda hits, path: hits.get(path, {}).get("count", 0)
    visitors, earlier = count(now, "/"), count(before, "/")
    share = lambda n: f"{round(100 * n / visitors)}%" if visitors else "-"
    print(f"Home page, {start:%d %b} to {end - second:%d %b %Y} (India time)")
    print(f"Visitors: {visitors} (the {args.days} days before: {earlier})\n")
    print(f"{'':24}{'saw it':>8}{'% saw':>7}{'tapped':>8}{'% tapped':>10}{'before':>8}")
    for name in NAMES + ["Jump world"]:
        seen, tap = count(now, "home-seen: " + name), count(now, "home-tap: " + name)
        saw = (str(seen), share(seen)) if name in NAMES else ("-", "-")
        print(f"{name:24}{saw[0]:>8}{saw[1]:>7}{tap:>8}{share(tap):>10}{count(before, 'home-tap: ' + name):>8}")
    print("\nWhere they came from:")
    for r in refs:
        print(f"  {r.get('name') or 'Direct or unknown'}: {r['count']}")
    if not refs:
        print("  nothing yet")
    if visitors < 100:
        print("\nFewer than 100 visitors: too few to call a winner. Treat differences as hints.")


if __name__ == "__main__":
    main()
