"""Retry with backoff for flaky operations (not for assertions)."""

import time
from typing import Callable, TypeVar, Optional

from src.models.types import RetryOptions

T = TypeVar("T")

DEFAULT_MAX_ATTEMPTS = 3
DEFAULT_DELAY_MS = 500
DEFAULT_BACKOFF_MULTIPLIER = 2.0


class RetryService:
    def execute_with_retry(
        self, fn: Callable[[], T], options: Optional[RetryOptions] = None
    ) -> T:
        opts = options or {}
        max_attempts = opts.get("maxAttempts", DEFAULT_MAX_ATTEMPTS)
        delay_ms = opts.get("delayMs", DEFAULT_DELAY_MS)
        backoff_multiplier = opts.get("backoffMultiplier", DEFAULT_BACKOFF_MULTIPLIER)
        last_error: Optional[Exception] = None
        for attempt in range(1, max_attempts + 1):
            try:
                return fn()
            except Exception as e:
                last_error = e
                if attempt < max_attempts:
                    wait_sec = (delay_ms / 1000.0) * (backoff_multiplier ** (attempt - 1))
                    time.sleep(wait_sec)
        if last_error is None:
            raise RuntimeError("execute_with_retry: no error captured")
        raise last_error
