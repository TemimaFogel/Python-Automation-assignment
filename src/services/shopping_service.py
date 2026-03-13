"""
Implements search, add-to-cart, and cart-total assertion flows.
Orchestrates pages and artifact capture (screenshots, traces).
"""

from typing import List

import allure

from src.models.types import AppConfig
from src.core.logger import Logger
from src.core.artifact_service import ArtifactService
from src.core.retry_service import RetryService
from src.utils.price_parser import PriceParser
from src.pages.home_page import HomePage
from src.pages.search_results_page import SearchResultsPage
from src.pages.product_page import ProductPage
from src.pages.cart_page import CartPage


class ShoppingService:
    def __init__(
        self,
        home_page: HomePage,
        search_results_page: SearchResultsPage,
        product_page: ProductPage,
        cart_page: CartPage,
        config: AppConfig,
        logger: Logger,
        artifact_service: ArtifactService,
        retry_service: RetryService,
        price_parser: PriceParser,
    ) -> None:
        self._home_page = home_page
        self._search_results_page = search_results_page
        self._product_page = product_page
        self._cart_page = cart_page
        self._config = config
        self._logger = logger
        self._artifact_service = artifact_service
        self._retry_service = retry_service
        self._price_parser = price_parser

    def authenticate(self) -> None:
        """No-op: demo site does not require login for the current flow. Extension point for future auth."""
        self._logger.debug("Authentication skipped (not required for this flow).")

    def search_items_by_name_under_price(
        self,
        query: str,
        max_price: float,
        limit: int = 5,
    ) -> List[str]:
        self._logger.info("Search (limit enforced)", {"query": query, "maxPrice": max_price, "limit": limit})
        with allure.step("Open home page"):
            self._home_page.goto()
        with allure.step("Search for item"):
            self._home_page.search(query)
            self._search_results_page.wait_until_ready()
            self._search_results_page.apply_price_filter_if_present(max_price)
        with allure.step("Collect products under max price"):
            return self._search_results_page.get_product_urls_under_price(max_price, limit)

    def add_items_to_cart(self, urls: List[str]) -> int:
        with allure.step("Add selected item to cart"):
            return self._add_items_to_cart_impl(urls)

    def _add_items_to_cart_impl(self, urls: List[str]) -> int:
        added_count = 0
        skipped_invalid = 0
        skipped_no_add_to_cart_support = 0
        skipped_add_to_cart_failed = 0
        skipped_no_success_signal = 0

        for i, url in enumerate(urls):
            self._logger.info("Add-to-cart attempt", {"index": i, "url": url})
            self._product_page.goto(url)
            if self._product_page.is_invalid_product_page():
                self._logger.warn("Invalid product page (skipped)", {"url": url, "index": i})
                skipped_invalid += 1
                self._artifact_service.save_screenshot(self._product_page.get_page(), f"add-to-cart_{i}_invalid")
                continue

            if not self._product_page.is_add_to_cart_supported():
                self._logger.warn("Product page does not support Add to cart (skipped)", {"url": url, "index": i})
                skipped_no_add_to_cart_support += 1
                self._artifact_service.save_screenshot(self._product_page.get_page(), f"add-to-cart_{i}_no-support")
                continue

            def _add_one_item() -> None:
                self._product_page.select_random_variants()
                self._product_page.click_add_to_cart()

            try:
                self._retry_service.execute_with_retry(
                    _add_one_item,
                    options={"maxAttempts": 3, "delayMs": 500, "backoffMultiplier": 2.0},
                )
            except Exception as err:
                self._logger.warn("Add to cart button/click failed (skipped)", {"url": url, "index": i, "error": str(err)})
                skipped_add_to_cart_failed += 1
                self._artifact_service.save_screenshot(self._product_page.get_page(), f"add-to-cart_{i}_failed")
                continue

            self._logger.info("Add to cart button found and clicked", {"url": url, "index": i})
            if self._product_page.did_add_to_cart_succeed():
                added_count += 1
                self._logger.info("Add-to-cart success signal seen; counted as added", {"url": url, "index": i})
            else:
                self._logger.warn("Add-to-cart success signal not seen (skipped)", {"url": url, "index": i})
                skipped_no_success_signal += 1
            self._artifact_service.save_screenshot(self._product_page.get_page(), f"add-to-cart_{i}")

        self._logger.info(
            "Add-to-cart summary",
            {
                "attempted": len(urls),
                "added": added_count,
                "skippedInvalid": skipped_invalid,
                "skippedNoAddToCartSupport": skipped_no_add_to_cart_support,
                "skippedAddToCartFailed": skipped_add_to_cart_failed,
                "skippedNoSuccessSignal": skipped_no_success_signal,
            },
        )
        return added_count

    def assert_cart_total_not_exceeds(self, budget_per_item: float, items_count: int) -> None:
        with allure.step("Validate cart total"):
            self._assert_cart_total_impl(budget_per_item, items_count)

    def _assert_cart_total_impl(self, budget_per_item: float, items_count: int) -> None:
        if items_count == 0:
            raise RuntimeError("No items were added to cart; cannot assert cart total.")
        page = self._cart_page.get_page()
        self._artifact_service.start_trace(page)
        self._cart_page.goto()
        if self._cart_page.is_invalid_cart_page():
            raise RuntimeError("Cart page is invalid or missing")
        total = self._cart_page.get_cart_total()
        threshold = items_count * budget_per_item
        self._logger.info("Cart assertion", {"total": total, "threshold": threshold, "itemsCount": items_count, "budgetPerItem": budget_per_item})
        if total > threshold:
            self._artifact_service.save_screenshot(page, "cart-assert")
            self._artifact_service.save_trace(page, "cart-assert")
            self._logger.error("Cart total exceeds threshold", {"total": total, "threshold": threshold})
            raise RuntimeError(f"Cart total {total} exceeds threshold {threshold}")
        self._artifact_service.save_screenshot(page, "cart-assert")
        self._artifact_service.save_trace(page, "cart-assert")
