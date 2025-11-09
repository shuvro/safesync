from __future__ import annotations

class RetryableError(Exception):
    """Raised for transient failures that are safe to retry."""

class NonRetryableError(Exception):
    """Raised for logic/validation failures that must not be retried."""

class TimeoutExceeded(RetryableError):
    """Raised when retry loop exceeds allotted time."""
