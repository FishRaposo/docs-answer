"""The one API error type — handlers raise it; middleware emits the envelope."""

from __future__ import annotations


class ApiException(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        *,
        details: object | None = None,
        status: int = 400,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details
        self.status = status


def not_found(what: str) -> ApiException:
    return ApiException("not_found", f"{what} not found", status=404)


def forbidden(what: str = "action") -> ApiException:
    return ApiException("forbidden", f"{what} denied", status=403)


def validation(message: str, details: object | None = None) -> ApiException:
    return ApiException("validation_error", message, details=details, status=422)
