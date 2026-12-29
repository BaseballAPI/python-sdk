"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~baseballapi.Client` a call returns a :class:`~baseballapi.Response`, on
:class:`~baseballapi.AsyncClient` an awaitable :class:`~baseballapi.AsyncResponse`.

Every plan opens every call. The plan sets how far back it reads: https://baseballapi.net/pricing

``league`` is one of ``mlb``, ``negro``, ``npb`` (Japan), ``kbo`` (Korea), ``cpbl`` (Taiwan), ``lmp`` (Mexico), ``lvbp``
(Venezuela), ``cuba``, ``germany``, ``czech`` and ``intl``. Ids start with what they name: ``gm_`` a game, ``tm_`` a team,
``pl_`` a person and ``pk_`` a ground. ``stage`` is ``regular``, ``postseason``, ``all_star``, ``exhibition`` or ``other``.
A page holds up to 50 rows.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Generic, Mapping, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" is a word Python keeps for itself, so the methods say date_from and date_to.
        named = {{"date_from": "from", "date_to": "to"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Games(_Resource[R]):
    """Results, schedules, line scores, box scores and every play."""

    def list(self, league: str, date: Optional[Day] = None, *, date_from: Optional[Day] = None,
             date_to: Optional[Day] = None, team_id: Optional[str] = None, opponent_id: Optional[str] = None,
             park_id: Optional[str] = None, season: Optional[int] = None, stage: Optional[str] = None,
             status: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/{league}/games``: games of a league by day, dates, season, team, opponent, ground, stage
        or status, newest day first."""
        return self._get("/v1/{league}/games", league=league, date=date, date_from=date_from, date_to=date_to,
                         team_id=team_id, opponent_id=opponent_id, park_id=park_id, season=season, stage=stage,
                         status=status, per_page=per_page, page=page, cursor=cursor)

    def get(self, league: str, game_id: str) -> R:  # noqa: A002
        """``GET /v1/{league}/games/{id}``: one game: the score by inning, the weather, the umpires, and each
        side's days off and travel."""
        return self._get("/v1/{league}/games/{id}", league=league, id=game_id)

    def box_score(self, league: str, game_id: str) -> R:  # noqa: A002
        """``GET /v1/{league}/games/{id}/boxscore``: every batter's and pitcher's line, for both sides."""
        return self._get("/v1/{league}/games/{id}/boxscore", league=league, id=game_id)

    def plays(self, league: str, game_id: str) -> R:  # noqa: A002
        """``GET /v1/{league}/games/{id}/plays``: every plate appearance in order, with its pitches where they
        were recorded."""
        return self._get("/v1/{league}/games/{id}/plays", league=league, id=game_id)

    def yesterday(self) -> R:
        """``GET /v1/results/yesterday``: every game finished yesterday, in every league."""
        return self._get("/v1/results/yesterday")

    def changes(self, league: str, since: Optional[Union[str, datetime]] = None, *, per_page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/{league}/changes``: games added, updated or removed since a time, oldest change first,
        and what changed in each."""
        return self._get("/v1/{league}/changes", league=league, since=since, per_page=per_page, cursor=cursor)


class Leagues(_Resource[R]):
    """The leagues, their tables, clubs and leaders."""

    def list(self) -> R:
        """``GET /v1/leagues``: every league, with its seasons and how much of the record its games carry."""
        return self._get("/v1/leagues")

    def fields(self, league: str, *, part: Optional[str] = None) -> R:
        """``GET /v1/{league}/fields``: how often each field of a league is filled, and from which season."""
        return self._get("/v1/{league}/fields", league=league, part=part)

    def standings(self, league: str, season: Optional[int] = None, *, date: Optional[Day] = None) -> R:
        """``GET /v1/{league}/standings``: the table of a season, at its end or after any ``date``."""
        return self._get("/v1/{league}/standings", league=league, season=season, date=date)

    def teams(self, league: str, season: Optional[int] = None, *, per_page: Optional[int] = None,
              page: Optional[int] = None) -> R:
        """``GET /v1/{league}/teams``: the clubs of a league, with their earlier names and their first and
        last seasons."""
        return self._get("/v1/{league}/teams", league=league, season=season, per_page=per_page, page=page)

    def leaders(self, league: str, group: str, stat: str, *, season: Optional[int] = None,
                stage: Optional[str] = None, team_id: Optional[str] = None, qualified: Optional[bool] = None,
                per_page: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/{league}/leaders``: a season's leaders in any batting or pitching figure, for ``mlb`` and
        ``negro``."""
        return self._get("/v1/{league}/leaders", league=league, group=group, stat=stat, season=season, stage=stage,
                         team_id=team_id, qualified=qualified, per_page=per_page, page=page)

    def minors(self, *, season: Optional[int] = None, league: Optional[str] = None, name: Optional[str] = None,
               team_id: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/minors/team-seasons``: minor league clubs season by season: their records."""
        return self._get("/v1/minors/team-seasons", season=season, league=league, name=name, team_id=team_id,
                         per_page=per_page, page=page)


class Players(_Resource[R]):
    """Players: who they are, their seasons and their games."""

    def search(self, name: str, *, per_page: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/players``: players, managers, coaches and umpires of the US major leagues by name."""
        return self._get("/v1/players", name=name, per_page=per_page, page=page)

    def get(self, player_id: str) -> R:  # noqa: A002
        """``GET /v1/players/{id}``: one person: names, birth, bats and throws, height, weight, and each role
        with its dates."""
        return self._get("/v1/players/{id}", id=player_id)

    def stats(self, player_id: str, season: Optional[int] = None, *, league: Optional[str] = None,  # noqa: A002
              stage: Optional[str] = None, group: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/stats``: batting and pitching by season, league, team and stage, with career
        totals."""
        return self._get("/v1/players/{id}/stats", id=player_id, season=season, league=league, stage=stage,
                         group=group)

    def games(self, player_id: str, season: Optional[int] = None, *, date_from: Optional[Day] = None,  # noqa: A002
              date_to: Optional[Day] = None, stage: Optional[str] = None, group: Optional[str] = None,
              per_page: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/players/{id}/games``: every game a player played, newest first, with his line."""
        return self._get("/v1/players/{id}/games", id=player_id, season=season, date_from=date_from, date_to=date_to,
                         stage=stage, group=group, per_page=per_page, page=page)

    def injuries(self, *, player_id: Optional[str] = None, team_id: Optional[str] = None, season: Optional[int] = None,
                 date: Optional[Day] = None, per_page: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/mlb/injuries``: spells on the MLB injured list since 2009, the newest first."""
        return self._get("/v1/mlb/injuries", player_id=player_id, team_id=team_id, season=season, date=date,
                         per_page=per_page, page=page)


class Parks(_Resource[R]):
    """The grounds."""

    def list(self, season: Optional[int] = None, *, per_page: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/parks``: every major league ground, or those used in a season."""
        return self._get("/v1/parks", season=season, per_page=per_page, page=page)

    def get(self, park_id: str) -> R:  # noqa: A002
        """``GET /v1/parks/{id}``: one ground, and season by season its games, runs a game and park factor."""
        return self._get("/v1/parks/{id}", id=park_id)


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, the calls used and left, and the days it reads. Not counted as a call."""
        return self._get("/v1/usage")
