"""One game: the line score, and every batter and pitcher.

Run: BASEBALL_API_KEY=... python examples/box_score.py mlb gm_53qwacr1
"""

import sys

from baseballapi import APIError, Client

league, game_id = sys.argv[1:3] if len(sys.argv) > 2 else ("mlb", "gm_53qwacr1")
with Client() as baseball:
    try:
        game, box = baseball.games.get(league, game_id), baseball.games.box_score(league, game_id)
    except APIError as e:
        sys.exit(str(e))
    print(f"{game['date']}, {game['venue']}")
    line = game["line_score"] or {}
    for side in ("away", "home"):
        innings = " ".join("x" if n is None else str(n) for n in (line.get(side) or {}).get("innings") or [])
        print(f"{game[side]['name']:<26} {innings}  {game[side]['runs']}")

    def cells(row, *names):
        # Not every league records every figure.
        return " ".join(f"{'-' if row[n] is None else row[n]:>2}" for n in names)

    for side in ("away", "home"):
        print(f"\n{game[side]['name']:<26}  AB  R  H BI BB SO")
        for x in box[side]["batting"]:
            name = ("  " if x["substitute"] else "") + x["player"]["name"]
            print(f"{name:<26}  {cells(x, 'ab', 'r', 'h', 'rbi', 'bb', 'so')}")
        print(f"{'':<26}  IP  H  R ER BB SO")
        for x in box[side]["pitching"]:
            print(f"{x['player']['name']:<26} {x['innings'] or '-':>3} {cells(x, 'h', 'r', 'er', 'bb', 'so')}  {x['decision'] or ''}")
