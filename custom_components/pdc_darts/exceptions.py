"""Exceptions raised by PDC Darts Live data providers."""

from __future__ import annotations


class PdcDartsError(Exception):
    """Base error for the integration."""

    #: Machine readable status exposed by ``sensor.pdc_darts_api_status``.
    status: str = "error"


class ApiConnectionError(PdcDartsError):
    """The provider could not be reached (DNS, TLS, connection reset...)."""

    status = "connection_error"


class ApiTimeoutError(ApiConnectionError):
    """The provider did not answer in time."""

    status = "timeout"


class ApiResponseError(PdcDartsError):
    """The provider answered with data that cannot be used."""

    status = "invalid_response"


class ApiNotFoundError(ApiResponseError):
    """The requested resource (e.g. a match) does not exist."""

    status = "not_found"


class ApiHttpError(PdcDartsError):
    """The provider answered with an unexpected HTTP status."""

    status = "http_error"

    def __init__(
        self, message: str, *, http_status: int | None = None, retry_after: float | None = None
    ) -> None:
        """Store the HTTP status and the Retry-After delay (seconds), if any."""
        super().__init__(message)
        self.http_status = http_status
        self.retry_after = retry_after


class ApiServerError(ApiHttpError):
    """HTTP 5xx."""

    status = "server_error"


class ApiForbiddenError(ApiHttpError):
    """HTTP 401/403: access refused by the provider. Never bypassed."""

    status = "forbidden"


class ApiRateLimitError(ApiHttpError):
    """HTTP 429: too many requests."""

    status = "rate_limited"
