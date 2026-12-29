"""The baseball games of yesterday, today and tomorrow, league by league. Works on the free key.

Run: BASEBALL_API_KEY=... python examples/quickstart.py
"""

from baseballapi import Client

with Client() as baseball:
    print("Yesterday")
    for g in baseball.games.yesterday().items():
        print(f"  {g['league']:<8} {g['away']['name']:>28} {g['away']['runs']:>3} - {g['home']['runs']:<3} {g['home']['name']}")
    print("Today")
    count = 0
    for x in baseball.leagues.list().items():
        # A league at rest has no games, and the season records of the minor leagues hold none.
        if x["resting"] or not x["games"]:
            continue
        for g in baseball.games.list(x["league"], "today").items():
            count += 1
            away, home = ("" if g[side]["runs"] is None else g[side]["runs"] for side in ("away", "home"))
            print(f"  {g['league']:<8} {g['away']['name']:>28} {away!s:>3} - {home!s:<3} {g['home']['name']}  {g['start_local'] or ''} {g['status']}")
    if not count:
        print("  No games")
