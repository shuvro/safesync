import time
import types

import pytest

from safesync.retry import retry, BackoffPolicy, now
from safesync.errors import RetryableError, TimeoutExceeded, NonRetryableError

class DummyClock:
    """Deterministic clock for tests."""
    def __init__(self):
        self.t = 0.0
    def __call__(self):
        return self.t
    def advance(self, dt):
        self.t += dt

def test_success_without_retries(monkeypatch):
    # Arrange
    calls = {"n": 0}
    @retry(timeout_s=1.0, backoff=BackoffPolicy(base=0, factor=1, max_delay=0))
    def fn():
        calls["n"] += 1
        return 42
    # Act
    result = fn()
    # Assert
    assert result == 42
    assert calls["n"] == 1

def test_retries_then_succeeds(monkeypatch):
    # Use deterministic clock + zero sleep to make test fast
    clock = DummyClock()
    monkeypatch.setattr("safesync.retry.now", clock)
    monkeypatch.setattr("time.sleep", lambda s: clock.advance(s))

    attempts = {"n": 0}
    @retry(timeout_s=10.0, backoff=BackoffPolicy(base=0.1, factor=1.0, max_delay=0.1))
    def fn():
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise RetryableError("transient")
        return "ok"

    assert fn() == "ok"
    assert attempts["n"] == 3  # 2 failures + 1 success

def test_timeout_raises(monkeypatch):
    clock = DummyClock()
    monkeypatch.setattr("safesync.retry.now", clock)
    monkeypatch.setattr("time.sleep", lambda s: clock.advance(s))

    @retry(timeout_s=0.25, backoff=BackoffPolicy(base=0.1, factor=1.0, max_delay=0.1))
    def fn():
        raise RetryableError("keeps failing")

    with pytest.raises(TimeoutExceeded):
        fn()

def test_non_retryable_bubbles(monkeypatch):
    @retry(timeout_s=1.0)
    def fn():
        raise NonRetryableError("logic bug")

    with pytest.raises(NonRetryableError):
        fn()
