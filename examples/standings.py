"""The table of a league and a season. A past season needs a plan that reads it.

Run: BASEBALL_API_KEY=... python examples/standings.py mlb 2026
"""

import sys

from baseballapi import APIError, Client

league = sys.argv[1] if len(sys.argv) > 1 else "mlb"
season = int(sys.argv[2]) if len(sys.argv) > 2 else None
with Client() as baseball:
    try:
        table = baseball.leagues.standings(league, season)
    except APIError as e:
        sys.exit(str(e))
    group = object()
    for x in table.items():
        if x["group"] != group:
            group = x["group"]
            print(f"\n{group or league.upper()}, to {x['as_of']}\n{'':<28}    W    L   Pct    GB   Home   Away   Ten")
        print(f"{x['team_name']:<28} {x['wins']:>4} {x['losses']:>4} {x['win_pct'] or 0:.3f} {x['games_back'] or '-'!s:>5} {x['home_record'] or '':>6} {x['away_record'] or '':>6} {x['last_ten'] or '':>5}")
