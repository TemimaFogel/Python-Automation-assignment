"""Read base URL, report root, and max search pages from environment."""

import os


def get_base_url_from_env() -> str:
    return os.environ.get("BASE_URL", "https://demowebshop.tricentis.com")


def get_report_root_from_env() -> str:
    return os.environ.get("REPORT_ROOT", "reports")


def get_max_search_pages_from_env() -> int:
    v = os.environ.get("MAX_SEARCH_PAGES")
    if v is None or v == "":
        return 3
    try:
        n = int(v)
        return 3 if n < 1 else min(n, 20)
    except ValueError:
        return 3
