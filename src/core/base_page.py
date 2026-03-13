"""Common page lifecycle and element resolution for page objects."""

from typing import List, Optional

from playwright.sync_api import Page, Locator

from src.models.types import AppConfig, ElementKey
from src.core.locator_resolver import LocatorResolver
from src.config import get_config


class BasePage:
    def __init__(
        self,
        page: Page,
        locator_resolver: LocatorResolver,
        config: Optional[AppConfig] = None,
    ) -> None:
        self._page = page
        self._locator_resolver = locator_resolver
        self._config = config or get_config()

    @property
    def page(self) -> Page:
        return self._page

    @property
    def config(self) -> AppConfig:
        return self._config

    @property
    def locator_resolver(self) -> LocatorResolver:
        return self._locator_resolver

    def resolve(self, element_key: ElementKey) -> Locator:
        return self._locator_resolver.resolve(self._page, element_key)

    def try_resolve(
        self,
        element_key: ElementKey,
        options: Optional[dict] = None,
    ) -> Optional[Locator]:
        return self._locator_resolver.try_resolve(self._page, element_key, options or {})

    def dismiss_blocking_overlay(self, overlay_keys: List[ElementKey]) -> None:
        check_timeout_ms = 400
        hide_timeout_ms = 1500
        for key in overlay_keys:
            loc = self.try_resolve(key, {"timeoutMs": check_timeout_ms})
            if not loc:
                continue
            loc.click()
            try:
                loc.wait_for(state="hidden", timeout=hide_timeout_ms)
            except Exception:
                pass
            print("[BasePage] Overlay found and dismissed via:", key)
            return
        print("[BasePage] No blocking overlay present")

    def get_page(self) -> Page:
        return self._page

    def goto(self, path: str) -> None:
        if path.startswith("http"):
            url = path
        else:
            base = self._config["baseUrl"].rstrip("/")
            url = f"{base}{path}" if path.startswith("/") else f"{base}/{path}"
        self._page.goto(url)
