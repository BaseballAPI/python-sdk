"""The official Python client for the Baseball API (https://baseballapi.net).

MLB, NPB, KBO and more: games, box scores, play by play, standings, leaders, players, career statistics and parks.

>>> from baseballapi import Client
>>> baseball = Client("...")
>>> for game in baseball.games.yesterday().items():
...     print(game["away"]["name"], game["away"]["runs"], game["home"]["runs"], game["home"]["name"])
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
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
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
    "BaseballAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "UpgradeRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "QuotaExceededError",
    "ServerError",
    "__version__",
]
