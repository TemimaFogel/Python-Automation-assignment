"""
Resolve element key to Playwright Locator via registry.
Tries candidates in order; on final failure saves screenshot and raises.
"""

from typing import TYPE_CHECKING, Optional

from src.models.types import ElementKey, LocatorCandidate, LocatorRegistry
from src.core.logger import Logger
from src.core.artifact_service import ArtifactService

if TYPE_CHECKING:
    from playwright.sync_api import Page, Locator

RESOLVE_TIMEOUT_MS = 5000


class LocatorResolver:
    def __init__(
        self,
        registry: LocatorRegistry,
        logger: Logger,
        artifact_service: ArtifactService,
    ) -> None:
        self._registry = registry
        self._logger = logger
        self._artifact_service = artifact_service

    def try_resolve(
        self,
        page: "Page",
        element_key: ElementKey,
        options: Optional[dict] = None,
    ) -> Optional["Locator"]:
        opts = options or {}
        timeout_ms = opts.get("timeoutMs", 2000)
        candidates = self._registry.get(element_key)
        if not candidates:
            return None
        for i, c in enumerate(candidates):
            try:
                locator = self._build_locator(page, c)
                locator.wait_for(state="visible", timeout=timeout_ms)
                value_hint = c["value"][:50] + "…" if len(c["value"]) > 50 else c["value"]
                self._logger.info(
                    "Locator resolved (tryResolve)",
                    {
                        "elementKey": element_key,
                        "candidateIndex": i,
                        "totalAttempts": len(candidates),
                        "strategy": c["strategy"],
                        "valueHint": value_hint,
                    },
                )
                return locator
            except Exception:
                continue
        return None

    def resolve(self, page: "Page", element_key: ElementKey) -> "Locator":
        candidates = self._registry.get(element_key)
        if not candidates:
            self._logger.error("No locator candidates for element", {"elementKey": element_key})
            raise ValueError(f"No locator candidates for element: {element_key}")
        last_error: Optional[Exception] = None
        for i, c in enumerate(candidates):
            try:
                locator = self._build_locator(page, c)
                locator.wait_for(state="visible", timeout=RESOLVE_TIMEOUT_MS)
                value_hint = c["value"][:50] + "…" if len(c["value"]) > 50 else c["value"]
                self._logger.info(
                    "Locator resolved",
                    {
                        "elementKey": element_key,
                        "candidateIndex": i,
                        "totalAttempts": len(candidates),
                        "strategy": c["strategy"],
                        "valueHint": value_hint,
                    },
                )
                return locator
            except Exception as e:
                last_error = e
                self._logger.warn("Locator candidate failed", {"elementKey": element_key, "candidateIndex": i})
        self._logger.error("All locator candidates failed", {"elementKey": element_key, "attemptCount": len(candidates)})
        screenshot_path = self._artifact_service.save_screenshot(page, f"locator-fail_{element_key}")
        self._logger.error("Screenshot saved on locator failure", {"screenshotPath": screenshot_path})
        if last_error is not None:
            raise last_error
        raise ValueError(f"All locator candidates failed for element: {element_key}")

    def _build_locator(self, page: "Page", candidate: LocatorCandidate) -> "Locator":
        strategy = candidate["strategy"]
        value = candidate["value"]
        if strategy == "xpath":
            return page.locator(f"xpath={value}")
        if strategy == "css":
            return page.locator(value)
        if strategy == "role":
            return page.get_by_role("button", name=value)
        return page.locator(value)
