"""Official Python client for Valo.Data, the ValoTCG trading card price API.

Data: ValoTCG (https://valotcg.com).
"""

from . import models, types
from ._client import DEFAULT_BASE_URL, AsyncValoData, ValoData
from ._errors import (
    APIConnectionError,
    AuthenticationError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ServerError,
    ValidationError,
    ValoDataError,
)
from ._pagination import apaginate, paginate
from ._response import Meta, Response
from ._version import __version__

__all__ = [
    "DEFAULT_BASE_URL",
    "APIConnectionError",
    "AsyncValoData",
    "AuthenticationError",
    "Meta",
    "NotFoundError",
    "PermissionDeniedError",
    "RateLimitError",
    "Response",
    "ServerError",
    "ValidationError",
    "ValoData",
    "ValoDataError",
    "__version__",
    "apaginate",
    "models",
    "paginate",
    "types",
]
