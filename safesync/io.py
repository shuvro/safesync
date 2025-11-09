from __future__ import annotations

import random

from .errors import RetryableError, NonRetryableError

def flaky_remote_call(prob_fail: float = 0.7) -> str:
    """A tiny demo function that sometimes fails transiently.


    Raises RetryableError for transient issues and NonRetryableError for logic errors.
    """
    r = random.random()
    if r < prob_fail:
        raise RetryableError("temporary network glitch")
    if r > 0.99:
        # simulate a validation/logic failure that should not be retried
        raise NonRetryableError("invalid request")
    return "ok"
