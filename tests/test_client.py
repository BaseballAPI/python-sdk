from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import baseballapi
from baseballapi import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    BaseballAPIError,
    UpgradeRequiredError,
    ValidationError,
)


def test_sends_the_key_in_a_header_and_never_in_the_address(baseball, q):
    q.page({})
    baseball.account.usage()
    r = q.requests[0]
    assert r.headers["X-API-Key"] == "key_test" and "Authorization" not in r.headers
    assert str(r.url) == "https://api.baseballapi.net/v1/usage"
    assert "key_test" not in repr(baseball)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("BASEBALL_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(BaseballAPIError, match="free key"):
            baseballapi.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("BASEBALL_API_KEY", " key_env ")
    assert baseballapi.Client()._headers["X-API-Key"] == "key_env"


def test_values_are_sent_as_the_api_reads_them(baseball, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    baseball.games.list("mlb", date_from=date(2026, 12, 1), date_to=late, per_page=10)
    assert q.query() == {"from": "2026-12-01", "to": "2026-12-20", "per_page": "10"}
    q.page([])
    baseball.games.changes("mlb", since=datetime(2026, 12, 24, 16, 0, tzinfo=timezone(timedelta(hours=7))))
    assert (q.path(), q.query()) == ("/v1/mlb/changes", {"since": "2026-12-24T09:00:00Z"})
    q.page([])
    baseball.leagues.leaders("mlb", "pitching", "era", qualified=False)
    assert q.query() == {"group": "pitching", "stat": "era", "qualified": "false"}


def test_ids_are_escaped_and_required(baseball, q):
    q.page({})
    baseball.players.get("a/b c?")
    assert q.path() == "/v1/players/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="id is required"):
        baseball.players.get("")


def test_an_answer_behaves_like_its_data(baseball, q):
    q.json(200, {"data": {"name": "Shohei Ohtani", "record": None}, "meta": {"plan": "Free"}},
           {"x-ratelimit-limit": "10", "x-ratelimit-remaining": "9", "x-ratelimit-reset": "12", "x-quota-remaining": "49"})
    p = baseball.players.get("pl_rtc34mz3")
    assert p["name"] == "Shohei Ohtani" and p.get("umpire", "-") == "-" and "name" in p
    assert p.rate_limit == baseballapi.RateLimit(10, 9, 12, 49) == baseball.last_rate_limit
    assert p.to_dict()["meta"] == {"plan": "Free"}
    assert list(p.items()) == []


def test_an_empty_meta_comes_as_a_list_and_is_read_as_nothing(baseball, q):
    q.json(200, {"data": {"id": "mt_1"}, "meta": []})
    m = baseball.games.get("mlb", "mt_1")
    assert m.meta == {} and not m.has_more
    assert m.rate_limit == baseballapi.RateLimit(None, None, None, None)


def test_items_walk_every_page_with_the_same_filters(baseball, q):
    q.page([1, 2], next_cursor="c_2")
    q.page([3], next_cursor=None)
    assert list(baseball.leagues.minors(name="durham").items()) == [1, 2, 3]
    assert q.query() == {"name": "durham", "cursor": "c_2"}


def test_a_page_number_is_dropped_once_a_cursor_takes_over(baseball, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(baseball.players.search("ohtani", page=3).items()) == [1, 2]
    assert q.query() == {"name": "ohtani", "cursor": "c_2"}


def test_a_path_keeps_its_ids_on_the_next_page(baseball, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(baseball.players.games("pl_1").items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/players/pl_1/games", {"cursor": "c_2"})


def test_items_stop_at_max_without_fetching_more(baseball, q):
    q.page([1, 2, 3], next_cursor="c_2")
    assert list(baseball.games.yesterday().items(max=3)) == [1, 2, 3]
    assert list(baseballapi.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


def test_a_list_that_only_counts_its_pages_is_walked_by_number(baseball, q):
    q.page([1], page=1, total_pages=2, next_page=2)
    q.page([2], page=2, total_pages=2, next_page=None)
    assert list(baseball.leagues.leaders("mlb", "batting", "hr", season=2026).items()) == [1, 2]
    assert q.query() == {"group": "batting", "stat": "hr", "season": "2026", "page": "2"}


def test_the_last_page_ends_the_walk_whatever_the_page_numbers_say(baseball, q):
    q.page([1], next_cursor=None, page=1, next_page=2)
    assert list(baseball.games.yesterday().items()) == [1] and len(q.requests) == 1


def test_the_changes_feed_ends_though_its_cursor_never_does(baseball, q):
    q.page([1, 2], next_cursor="c_2", more=True)
    q.page([3], next_cursor="c_3", more=False)
    page = baseball.games.changes("mlb")
    assert list(page.items()) == [1, 2, 3] and len(q.requests) == 2 and q.query() == {"cursor": "c_2"}
    q.page([], next_cursor="c_3", more=False)
    last = baseball.games.changes("mlb", cursor="c_3")
    assert not last.has_more and last.next_page() is None and last.next_cursor == "c_3"


def test_details_are_not_taken_for_rows(baseball, q):
    q.page({"id": "pk_1", "seasons": [1, 2]})
    assert list(baseball.parks.get("pk_1").items()) == []


def test_a_cursor_that_never_moves_cannot_loop_for_ever(baseball, q):
    for _ in range(3):
        q.page([], next_cursor="c_same")
    assert list(baseball.leagues.minors().items()) == []
    assert len(q.requests) == 2


@pytest.mark.parametrize("status,code,cls", [
    (400, "bad_request", ValidationError),
    (401, "unauthorized", AuthenticationError),
    (403, "upgrade_required", UpgradeRequiredError),
    (404, "not_found", NotFoundError),
    (405, "bad_request", APIError),
    (422, "unknown_parameter", ValidationError),
    (429, "quota_exceeded", QuotaExceededError),
])
def test_errors_become_exceptions_at_once(baseball, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "5"})
    with pytest.raises(cls) as e:
        baseball.games.get("mlb", "mt_1")
    assert (type(e.value), e.value.status, e.value.code) == (cls, status, code)
    assert str(e.value) == "Said plainly." and e.value.docs.endswith("/errors")
    assert slept == [] and len(q.requests) == 1


def test_an_error_page_that_is_not_json_is_still_an_error(baseball, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        baseball.account.usage()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        baseball.account.usage()
    assert e.value.code == "bad_response"


def test_the_minutes_limit_waits_as_long_as_the_api_says(baseball, q, slept):
    q.error(429, "rate_limited", {"retry-after": "7"})
    q.page([])
    baseball.games.yesterday()
    assert slept == [7.0]


def test_a_wait_longer_than_allowed_is_raised_not_slept(baseball, q, slept):
    q.error(429, "rate_limited", {"retry-after": "3600"})
    with pytest.raises(RateLimitError) as e:
        baseball.games.yesterday()
    assert e.value.retry_after == 3600 and slept == []


def test_server_errors_and_lost_connections_are_retried_then_raised(baseball, q, slept):
    q.error(503, "server_error")
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert baseball.games.yesterday().data == [5] and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        baseball.games.yesterday()


def test_any_path_can_be_asked_for_directly(baseball, q):
    q.page({})
    baseball.get("v1/{league}/games/{id}", {"league": "kbo", "id": "gm_1"})
    assert (q.path(), q.query()) == ("/v1/kbo/games/gm_1", {})
