# Baseball API: Python client

The official Python client for the [Baseball API](https://baseballapi.net): MLB since 1871, the Negro Leagues, NPB in Japan, KBO in Korea, CPBL in Taiwan, the US minor leagues and college baseball, and the leagues of Mexico, Venezuela, Cuba, Germany and Czechia. Games, line scores, box scores, every plate appearance, standings, league leaders, players with their careers, and park factors.

[Website](https://baseballapi.net) · [Documentation](https://baseballapi.net/documentation) · [Get a free key](https://baseballapi.net/account/register) · [Plans](https://baseballapi.net/pricing) · [Support](https://baseballapi.net/support)

```python
from baseballapi import Client

baseball = Client("your key")

for game in baseball.games.yesterday().items():
    print(game["league"], game["away"]["name"], game["away"]["runs"], game["home"]["runs"], game["home"]["name"])
```

That runs on the free key. In winter it is mostly the leagues of Mexico and Venezuela.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [games of a day](#games-of-a-day) · [a box score](#a-box-score) · [every plate appearance](#every-plate-appearance) · [standings](#standings) · [league leaders](#league-leaders) · [a career](#a-career) · [a player's last games](#a-players-last-games) · [two teams against each other](#two-teams-against-each-other) · [park factors](#park-factors) · [minor league games](#minor-league-games) · [injuries](#injuries) · [keep a copy current](#keep-a-copy-current) · [pandas](#results-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **MLB** | More than 220,000 games since 1871, nearly all with a line score and a box score |
| **Play by play** | Every plate appearance of more than 200,000 of them, with the pitches of more than 95,000 |
| **Negro Leagues** | Games, box scores and players |
| **Other leagues** | Japan, Korea, Taiwan, Mexico, Venezuela, Cuba, Germany, Czechia and international tournaments |
| **Minor leagues** | More than 250,000 games since 2005, from Triple-A to rookie ball, and season records of the clubs since 1877 |
| **College** | US college games since 2024 |
| **Injuries** | Every spell on the MLB injured list since 2009 |
| **Players** | Season and career batting and pitching, and every game played, for the US major leagues |
| **Around the game** | Weather, umpires, days off and distance travelled |
| **Grounds** | More than 500, with runs a game and a park factor by season |

What a league holds differs. `baseball.leagues.list()` says how many of its games have a box score, plays and pitches, and `baseball.leagues.fields("kbo")` how often each field is filled.

## Install

```bash
pip install git+https://github.com/BaseballAPI/python-sdk
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://baseballapi.net/account/register). No card is needed.
2. Set it as `BASEBALL_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from baseballapi import Client

with Client() as baseball:
    for x in baseball.leagues.list().items():
        print(x["league"], x["name"], x["country"], x["first_season"], "to", x["last_season"], x["games"], "games")
```

An answer behaves like the data inside it, and also tells you about the call:

```python
game = baseball.games.get("mlb", "gm_53qwacr1")
game["away"]["name"], game["away"]["runs"]       # ('Milwaukee Brewers', 4)
game["line_score"]["away"]["innings"]            # the runs of each inning
game.data                                        # the plain dict
game.meta                                        # paging, and notes on the answer
game.rate_limit.quota_remaining                  # calls left today, when the API says
```

A figure nobody recorded is `None`, never a zero. A box score from Korea, say, has hits and runs batted in but no walks.

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

Every call, for the games of yesterday, today and the days ahead, at 50 calls a day and 10 a minute. The [plans](https://baseballapi.net/pricing) read further back: this season and last, or every season held.

A date your plan does not reach raises `UpgradeRequiredError`, and its message names what opens it.

## Recipes

### Games of a day

```python
for game in baseball.games.list("mlb", "2026-09-27").items():
    print(game["start_local"], game["away"]["name"], game["away"]["runs"], game["home"]["runs"], game["home"]["name"], game["status"])

baseball.games.list("npb", "today")
baseball.games.list("mlb", season=2026, stage="postseason")
```

### A box score

```python
box = baseball.games.box_score("mlb", "gm_53qwacr1")
for side in ("away", "home"):
    for x in box[side]["batting"]:
        print(x["order"], x["player"]["name"], x["ab"], x["r"], x["h"], x["rbi"], x["bb"], x["so"])
    for x in box[side]["pitching"]:
        print(x["player"]["name"], x["innings"], x["h"], x["er"], x["bb"], x["so"], x["decision"] or "")
```

### Every plate appearance

```python
for play in baseball.games.plays("mlb", "gm_53qwacr1").items():
    print(play["half"], play["inning"], play["batter"]["name"], "against", play["pitcher"]["name"], play["result"], play["away_score"], play["home_score"])
```

`pitches` holds what became of each pitch, in order, in the games where that was recorded.

### Standings

```python
for x in baseball.leagues.standings("mlb", 2026).items():
    print(x["group"], x["rank"], x["team_name"], x["wins"], x["losses"], x["win_pct"], x["games_back"], x["streak"])

baseball.leagues.standings("mlb", date="2026-07-04")      # as it stood that day
```

### League leaders

```python
for x in baseball.leagues.leaders("mlb", "batting", "hr", season=2026).items(max=10):
    print(x["rank"], x["player_name"], x["value"])

baseball.leagues.leaders("mlb", "pitching", "era", season=2026)      # only pitchers who qualify
```

### A career

```python
player = baseball.players.search("ohtani")[0]
stats = baseball.players.stats(player["id"])
for x in stats["batting"]:
    print(x["season"], x["stage"], x["team_name"], x["games"], x["hr"], x["avg"], x["ops"])
for x in stats["career"]["batting"]:
    print("career,", x["stage"], x["games"], x["hr"], x["avg"], x["ops"])
```

### A player's last games

```python
for x in baseball.players.games("pl_437y78b8", group="batting").items(max=10):
    line = x["batting"]
    print(x["date"], x["home_or_away"], x["team_result"], line["h"], "for", line["ab"], line["hr"], "home runs")
```

### Two teams against each other

```python
games = baseball.games.list("mlb", team_id="tm_16md03rc", opponent_id="tm_2s0398bj")
print(games.meta["total"], "games")
for game in games.items(max=10):
    print(game["date"], game["away"]["name"], game["away"]["runs"], game["home"]["runs"], game["home"]["name"])
```

### Park factors

```python
park = baseball.parks.get("pk_1d14awt5")
for x in park["seasons"][-5:]:
    print(park["name"], x["season"], x["games"], "games,", x["runs_per_game"], "runs a game, factor", x["park_factor"])
```

### Minor league games

```python
for g in baseball.games.list("milb", "2026-08-15").items(max=20):
    print(g["level"], g["competition"], g["away"]["name"], g["away"]["runs"], g["home"]["runs"], g["home"]["name"])
```

### Injuries

```python
for x in baseball.players.injuries(season=2026).items(max=20):
    print(x["placed_date"], x["player_name"], x["team_name"], x["injury"], x["list"], x["off_date"])
```

`date="today"` gives who is on the list now. It is empty in winter. Where no return was published, `off_date` is empty and `off_by` is a day by which he was back.

### Keep a copy current

`changes` gives every game added, updated or removed, oldest change first. Keep its cursor, and go on from there next time:

```python
page = baseball.games.changes("mlb", since="2026-12-25T00:00:00Z")
for x in page.items(max=200):
    print(x["changed_at"], x["game_id"], x["change_type"], x["changed_parts"])
print("next time:", page.next_cursor)
```

### Results into pandas

```python
import pandas as pd

df = pd.json_normalize(list(baseball.games.list("mlb", season=2026, stage="regular").items()))
(df["home.runs"] > df["away.runs"]).mean()      # how often the home side wins
```

A season of 2,430 games is 49 calls.

## Every endpoint

The 20 endpoints here each link to their page in the documentation, with every parameter.

### Games

| Call | Endpoint | What it gives |
|---|---|---|
| `games.list()` | [`GET /v1/{league}/games`](https://baseballapi.net/documentation/games) | Games of a league by day, dates, season, team, opponent, ground, stage or status, newest day first |
| `games.get()` | [`GET /v1/{league}/games/{id}`](https://baseballapi.net/documentation/game) | One game: the score by inning, the weather, the umpires, and each side's days off and travel |
| `games.box_score()` | [`GET /v1/{league}/games/{id}/boxscore`](https://baseballapi.net/documentation/boxscore) | Every batter's and pitcher's line, for both sides |
| `games.plays()` | [`GET /v1/{league}/games/{id}/plays`](https://baseballapi.net/documentation/plays) | Every plate appearance in order, with its pitches where they were recorded |
| `games.yesterday()` | [`GET /v1/results/yesterday`](https://baseballapi.net/documentation/results-yesterday) | Every game finished yesterday, in every league |
| `games.changes()` | [`GET /v1/{league}/changes`](https://baseballapi.net/documentation/changes) | Games added, updated or removed since a time, oldest change first, and what changed in each |

### Leagues, tables and leaders

| Call | Endpoint | What it gives |
|---|---|---|
| `leagues.list()` | [`GET /v1/leagues`](https://baseballapi.net/documentation/leagues) | Every league, with its seasons and how much of the record its games carry |
| `leagues.fields()` | [`GET /v1/{league}/fields`](https://baseballapi.net/documentation/fields) | How often each field of a league is filled, and from which season |
| `leagues.standings()` | [`GET /v1/{league}/standings`](https://baseballapi.net/documentation/standings) | The table of a season, at its end or after any `date` |
| `leagues.teams()` | [`GET /v1/{league}/teams`](https://baseballapi.net/documentation/teams) | The clubs of a league, with their earlier names and their first and last seasons |
| `leagues.leaders()` | [`GET /v1/{league}/leaders`](https://baseballapi.net/documentation/leaders) | A season's leaders in any batting or pitching figure, for `mlb` and `negro` |
| `leagues.minors()` | [`GET /v1/minors/team-seasons`](https://baseballapi.net/documentation/minors-team-seasons) | Minor league clubs season by season since 1877: their records. Their games are in the league `milb` |

### Players

| Call | Endpoint | What it gives |
|---|---|---|
| `players.search()` | [`GET /v1/players`](https://baseballapi.net/documentation/players) | Players, managers, coaches and umpires of the US major leagues by name |
| `players.get()` | [`GET /v1/players/{id}`](https://baseballapi.net/documentation/player) | One person: names, birth, bats and throws, height, weight, and each role with its dates |
| `players.stats()` | [`GET /v1/players/{id}/stats`](https://baseballapi.net/documentation/player-stats) | Batting and pitching by season, league, team and stage, with career totals |
| `players.games()` | [`GET /v1/players/{id}/games`](https://baseballapi.net/documentation/player-games) | Every game a player played, newest first, with his line |
| `players.injuries()` | [`GET /v1/mlb/injuries`](https://baseballapi.net/documentation/injuries) | Spells on the MLB injured list since 2009, by player, team, season or day |

### Grounds

| Call | Endpoint | What it gives |
|---|---|---|
| `parks.list()` | [`GET /v1/parks`](https://baseballapi.net/documentation/parks) | Every major league ground, or those used in a season |
| `parks.get()` | [`GET /v1/parks/{id}`](https://baseballapi.net/documentation/park) | One ground, and season by season its games, runs a game and park factor |

### Your key

| Call | Endpoint | What it gives |
|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://baseballapi.net/documentation/usage) | The plan, the calls used and left, and the days it reads |

## Paging

Long lists come 50 rows a page. `items()` walks all of them, fetching as it goes:

```python
for x in baseball.players.games("pl_437y78b8").items():         # every game
    ...
for x in baseball.players.games("pl_437y78b8").items(max=20):  # the last 20
    ...
for page in baseball.leagues.leaders("mlb", "batting", "h", season=2026).pages():
    print(page.meta["page"], "of", page.meta["total_pages"])
```

Each page is one call.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from baseballapi import AsyncClient

async def main():
    async with AsyncClient() as baseball:
        a, b = await asyncio.gather(baseball.players.get("pl_rtc34mz3"), baseball.players.get("pl_437y78b8"))
        print(a["name"], b["name"])
        page = await baseball.games.yesterday()
        async for game in page.items():
            print(game["away"]["name"], game["away"]["runs"], game["home"]["runs"], game["home"]["name"])

asyncio.run(main())
```

## Errors

Every error extends `BaseballAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The dates are further back than your plan reads |
| `NotFoundError` | Nothing has that id |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's calls are spent. They start again at 00:00 UTC |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from baseballapi import NotFoundError, UpgradeRequiredError

try:
    game = baseball.games.get("mlb", "gm_53qwacr1")
except NotFoundError:
    print("No such game")
except UpgradeRequiredError as e:
    print(e)
```

The API's own list is on the [errors page](https://baseballapi.net/documentation/errors).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `baseball.last_rate_limit` holds the limits from the last answer, and `baseball.account.usage()` reads them in full without counting as a call.

The limits for each plan are on the [plans page](https://baseballapi.net/documentation/plans-and-limits).

## Settings

```python
Client(
    api_key=None,          # or BASEBALL_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `baseball.get("/v1/{league}/games/{id}", {"league": "mlb", "id": "gm_53qwacr1"})`.

## Questions

**Is there a free baseball API?** Yes. A [free key](https://baseballapi.net/account/register) reads the games of yesterday, today and the days ahead in every league, with no card.

**Does it have MLB box scores and play by play?** Yes: batting and pitching lines for nearly every game since 1871, and every plate appearance for more than 200,000 games.

**Does it cover NPB and KBO?** Yes, with `"npb"` and `"kbo"` in place of `"mlb"`: games, box scores and standings. League leaders, and players with their careers, are held for MLB and the Negro Leagues. The leagues of Taiwan, Mexico, Venezuela, Cuba, Germany and Czechia are there too.

**Does it have pitch by pitch data?** It has what became of each pitch, such as a ball, a called strike or a foul, where that was recorded. It has no speed or spin.

**Does it have minor league games?** Yes, since 2005, with `"milb"` in place of `"mlb"`. Each game says its `level` and its `competition`, such as the Texas League. For the years before there are the season records of the clubs, with `baseball.leagues.minors()`. Players are held for the US major leagues only.

**And college baseball?** Yes, since 2024, with `"college"`. Every answer for it has a line in `answer.meta["credit"]` that has to be shown with the data.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://baseballapi.net/documentation/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://baseballapi.net/support). For this client, open an [issue](https://github.com/BaseballAPI/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://baseballapi.net/terms).
