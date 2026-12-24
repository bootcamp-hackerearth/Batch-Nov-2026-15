"""Domain errors. Each carries the HTTP status the Sprint 2 API layer will return."""
from __future__ import annotations

from typing import Any, Optional


class TraceabilityError(Exception):
    http_status = 500

    def __init__(self, message: str, *, details: Optional[dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        return {"error": type(self).__name__, "message": self.message,
                "status": self.http_status, "details": self.details}


class ValidationError(TraceabilityError):
    """Input or business-rule violation (422)."""
    http_status = 422


class ConflictError(TraceabilityError):
    """Request conflicts with current state, e.g. lot on hold (409)."""
    http_status = 409


class NotFoundError(TraceabilityError):
    """Referenced record does not exist (404)."""
    http_status = 404


class TraceLimitError(TraceabilityError):
    """Trace exceeded RECALL_MAX_DEPTH; refusing to return a pruned result (R-05)."""
    http_status = 500


class TraceTimeoutError(TraceabilityError):
    """Trace exceeded TRACE_TIMEOUT_SECONDS (R-07)."""
    http_status = 504
