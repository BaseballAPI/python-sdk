"""A season's leaders in home runs, average and earned run average.

Run: BASEBALL_API_KEY=... python examples/leaders.py 2026
"""

import sys

from baseballapi import APIError, Client

season = int(sys.argv[1]) if len(sys.argv) > 1 else None
with Client() as baseball:
    for title, group, stat, look in (("Home runs", "batting", "hr", "{}"), ("Batting average", "batting", "avg", "{:.3f}"), ("Earned run average", "pitching", "era", "{:.2f}")):
        try:
            rows = baseball.leagues.leaders("mlb", group, stat, season=season)
        except APIError as e:
            sys.exit(str(e))
        print(f"\n{title}, {rows.meta['season']}")
        for x in rows.items(max=5):
            print(f"  {x['rank']:>2}  {x['player_name']:<26} {look.format(x['value'])}")
