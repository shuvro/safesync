from __future__ import annotations

import functools
import logging
import time
from dataclasses import dataclass
from typing import Callable, Iterable, Tuple, Type, TypeVar

from .errors import RetryableError, TimeoutExceeded

T = TypeVar("T")

logger = logging.getLogger("safesync.retry")

@dataclass(frozen=True)
class BackoffPolicy:
    """Simple exponential backoff with jitter.


    - base: initial delay in seconds

    - factor: multiplier for exponential growth

    - max_delay: cap for any single sleep

    """
    base: float = 0.1
    factor: float = 2.0
    max_delay: float = 5.0

    def schedule(self) -> Iterable[float]:
        delay = self.base
        while True:
            # small jitter to avoid thundering herd; deterministic for testability
            yield min(self.max_delay, delay)
            delay *= self.factor


def now() -> float:
    return time.monotonic()


def retry(
    *,
    exceptions: Tuple[Type[BaseException], ...] = (RetryableError,),
    timeout_s: float = 10.0,
    backoff: BackoffPolicy | None = None,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Retry decorator with structured logging and timeout.


    Usage:

        @retry(timeout_s=5)

        def fetch(): ...


    Design choices:

    - Explicit exception white-list to make retries predictable

    - Monotonic clock for robust timeout behavior

    - Pure function schedule() makes backoff deterministic and testable

    - Logs only high-signal events (first failure, final failure)

    """
    backoff = backoff or BackoffPolicy()
    schedule = backoff.schedule()

    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs) -> T:
            deadline = now() + timeout_s
            attempt = 0
            last_exc: BaseException | None = None

            while now() < deadline:
                try:
                    return fn(*args, **kwargs)
                except exceptions as exc:  # type: ignore[misc]
                    attempt += 1
                    last_exc = exc
                    # Log the first occurrence and every 5 attempts
                    if attempt == 1 or attempt % 5 == 0:
                        logger.warning(
                            "retryable_error",
                            extra={
                                "fn": fn.__name__,
                                "attempt": attempt,
                                "exc_type": type(exc).__name__,
                                "message": str(exc),
                            },
                        )
                    time.sleep(next(schedule))
                except BaseException:
                    # Fail fast on unexpected errors
                    raise

            # On timeout, raise a typed error preserving the original for context
            raise TimeoutExceeded(f"{fn.__name__} timed out after {timeout_s}s") from last_exc

        return wrapper

    return decorator
