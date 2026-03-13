"""Load config: baseUrl, timeouts, maxSearchPages from env."""

from typing import Optional

from src.models.types import AppConfig, Timeouts
from src.config.env import get_base_url_from_env, get_max_search_pages_from_env

DEFAULT_ACTION_TIMEOUT_MS = 30_000
DEFAULT_NAVIGATION_TIMEOUT_MS = 30_000

_cached_config: Optional[AppConfig] = None


def get_config() -> AppConfig:
    global _cached_config
    if _cached_config is not None:
        return _cached_config
    _cached_config = {
        "baseUrl": get_base_url_from_env(),
        "timeouts": {
            "actionTimeoutMs": DEFAULT_ACTION_TIMEOUT_MS,
            "navigationTimeoutMs": DEFAULT_NAVIGATION_TIMEOUT_MS,
        },
        "maxSearchPages": get_max_search_pages_from_env(),
    }
    return _cached_config
