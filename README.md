# safesync

A tiny, production-style example showing my approach to **error handling**, **testing**, and **code organization** in Python.

- `safesync/errors.py` — Typed exception hierarchy: `RetryableError`, `NonRetryableError`, `TimeoutExceeded`.
- `safesync/retry.py` — Small, focused **retry decorator** with exponential backoff, monotonic timeouts, and structured logging.
- `safesync/io.py` — Example function that raises retryable vs non‑retryable errors.
- `tests/test_retry.py` — Deterministic tests with `pytest` + `monkeypatch` (no real sleeping).

## Why it’s structured this way

1. **Typed errors** make retry behavior explicit and safe (no silent retries on logic bugs).  
2. **Monotonic clock** ensures timeouts behave predictably under clock skew.  
3. **Deterministic tests**: fake clock + patched `sleep` → fast and stable CI.  
4. **Separation of concerns**: tiny modules; easy to read, reuse, and review.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -U pip pytest
pytest
```

## Usage example

```python
from safesync.retry import retry

@retry(timeout_s=5.0)
def fetch():
    # call remote system; raise RetryableError on transient issues
    ...
```

## Notes

- Logging is minimal but high-signal (first failure, every 5 attempts, final failure).  
- Backoff is deterministic for tests via `BackoffPolicy.schedule()`.

---

**Author:** Nazmul Hoque Khan (https://github.com/shuvro)  
**License:** MIT
