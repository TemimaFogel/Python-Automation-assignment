"""Search results page: price filter, product list, and pagination."""

import re
from typing import List
from urllib.parse import urlparse

from playwright.sync_api import Locator, Page

from src.core.base_page import BasePage
from src.core.locator_resolver import LocatorResolver
from src.models.types import AppConfig
from src.utils.price_parser import PriceParser

ITEM_LINK_SELECTOR = ".item-box .product-title a, .product-item h2 a"
CARD_CONTAINER_SELECTOR = ".item-box, .product-item"
CARD_LINK_SELECTOR = f"{CARD_CONTAINER_SELECTOR} .product-title a, {CARD_CONTAINER_SELECTOR} h2 a"
PRICE_SELECTOR = ".item-box .price, .product-item .price, .prices .actual-price, [class*=\"price\"]"
PRICE_SELECTOR_ALT = ".price, .prices span"
PRICE_NEAR_LINK_MS = 300

READY_URL_MS = 10000
READY_CONTENT_MS = 12000
CHALLENGE_CHECK_MS = 1500

CHALLENGE_PAGE_REGEX = re.compile(
    r"checking your browser|before you access (eBay|ebay)|please wait\.{0,3}(redirect|verify)|verify you are (human|not a bot)",
    re.I,
)

NON_PRODUCT_PATHS = {
    "cart", "login", "search", "register", "wishlist", "contactus", "about-us", "conditions-of-use",
    "privacy-policy", "shipping-returns", "sitemap", "newproducts", "compareproducts", "recentlyviewedproducts",
    "blog", "news", "producttag", "tricentis", "books", "computers", "electronics", "apparel-shoes",
    "digital-downloads", "jewelry", "gift-cards", "accessories", "notebooks", "desktops", "cell-phones",
    "camera-photo", "customer", "productreviews", "wishlist", "cart",
}


class SearchResultsPage(BasePage):
    def __init__(
        self,
        page: Page,
        locator_resolver: LocatorResolver,
        price_parser: PriceParser,
        config: AppConfig | None = None,
    ) -> None:
        super().__init__(page, locator_resolver, config)
        self._price_parser = price_parser

    def assert_no_challenge_page(self) -> None:
        el = self.page.get_by_text(CHALLENGE_PAGE_REGEX).first
        try:
            el.wait_for(state="visible", timeout=CHALLENGE_CHECK_MS)
        except Exception:
            return
        raise RuntimeError("Blocked by verification / anti-bot page")

    def wait_until_ready(self) -> None:
        def url_ok(url) -> bool:
            try:
                parsed = urlparse(url)
                path = parsed.path or ""
                if path == "/search":
                    return True
                if "/books" in path or "/computers" in path or "/electronics" in path:
                    return True
                if "/apparel-shoes" in path or "/digital-downloads" in path or "/jewelry" in path or "/gift-cards" in path:
                    return True
                if len(path) > 1 and not path.startswith("/cart") and not path.startswith("/login"):
                    return True
                return False
            except Exception:
                return False

        try:
            self.page.wait_for_url(url_ok, timeout=READY_URL_MS)
        except Exception:
            raise RuntimeError(
                "Search results page did not load: URL did not reflect search or category (expected /search or category path)."
            )
        self.assert_no_challenge_page()
        try:
            self.page.locator(ITEM_LINK_SELECTOR).first.wait_for(state="visible", timeout=READY_CONTENT_MS)
            return
        except Exception:
            pass
        try:
            self.page.locator(CARD_LINK_SELECTOR).first.wait_for(state="visible", timeout=2000)
            return
        except Exception:
            raise RuntimeError(
                "Search results page did not become ready: no result links appeared (tried primary and card-based)."
            )

    def apply_price_filter_if_present(self, max_price: float) -> None:
        max_filter = self.try_resolve("price-filter-max", {"timeoutMs": 400})
        if not max_filter:
            return
        try:
            max_filter.fill(str(int(max_price)))
            self.page.wait_for_load_state("domcontentloaded")
        except Exception as err:
            print("[SearchResultsPage] Price filter found but interaction failed (fill/load). Continuing without filter.", {"maxPrice": max_price, "error": str(err)})

    def get_product_urls_under_price(self, max_price: float, limit: int) -> List[str]:
        max_pages = self.config.get("maxSearchPages") or 5
        seen: set[str] = set()
        urls: List[str] = []
        has_next = True
        page_count = 0
        print("[SearchResultsPage] getProductUrlsUnderPrice", {"maxPrice": max_price, "limit": limit, "maxPages": max_pages})

        while len(urls) < limit and has_next and page_count < max_pages:
            page_count += 1
            result = self._collect_urls_from_current_page(max_price, limit - len(urls))
            for u in result["results"]:
                if len(urls) >= limit:
                    break
                abs_url = self._to_absolute_url(u)
                if abs_url in seen:
                    continue
                seen.add(abs_url)
                urls.append(abs_url)
            print(
                "[SearchResultsPage] page",
                page_count,
                "| variant:",
                result["extractionVariant"],
                "candidates:",
                result["linksScanned"],
                "pricesRead:",
                result["pricesRead"],
                "invalidUrlSkipped:",
                result["invalidUrlSkipped"],
                "validAccepted:",
                result["passedFilter"],
                "| totalCollected:",
                len(urls),
                "limit:",
                limit,
            )
            if len(urls) >= limit:
                print("[SearchResultsPage] limit reached, stopping pagination", {"totalCollected": len(urls), "limit": limit})
                break
            has_next = self._go_to_next_page_if_present()

        if len(urls) == 0:
            raise RuntimeError("No product URLs extracted from search results (result links or price extraction failed).")
        return urls[:limit]

    def _collect_urls_from_current_page(
        self, max_price: float, max_count: int
    ) -> dict:
        self.assert_no_challenge_page()
        links_locator = self.page.locator(ITEM_LINK_SELECTOR)
        count = links_locator.count()
        extraction_variant = "link-first"
        if count == 0:
            links_locator = self.page.locator(CARD_LINK_SELECTOR)
            count = links_locator.count()
            extraction_variant = "card-based"
        if count == 0:
            raise RuntimeError("Search results page: no result links found (tried link-first and card-based).")
        print("[SearchResultsPage] extraction variant", {"extractionVariant": extraction_variant, "linkCount": count})

        results: List[str] = []
        prices_read = 0
        invalid_url_skipped = 0
        for i in range(count):
            if len(results) >= max_count:
                break
            link = links_locator.nth(i)
            try:
                href = link.get_attribute("href")
            except Exception:
                continue
            if not href:
                continue

            price = self._get_price_near_link(link)
            if price is not None:
                prices_read += 1
            if price is None or price > max_price:
                continue

            normalized = self._normalize_and_validate_product_url(href)
            if not normalized:
                invalid_url_skipped += 1
                print("[SearchResultsPage] URL skipped (invalid)", {"href": href[:80]})
                continue
            results.append(normalized)

        return {
            "results": results,
            "linksScanned": count,
            "pricesRead": prices_read,
            "passedFilter": len(results),
            "invalidUrlSkipped": invalid_url_skipped,
            "extractionVariant": extraction_variant,
        }

    def _get_price_near_link(self, link: Locator) -> float | None:
        strategies = [
            lambda: link.locator("xpath=ancestor::li").first.locator(PRICE_SELECTOR).first,
            lambda: link.locator("xpath=..").first.locator(PRICE_SELECTOR).first,
            lambda: link.locator("xpath=ancestor::*[contains(@class,\"item\")]").first.locator(PRICE_SELECTOR).first,
            lambda: link.locator("xpath=ancestor::li").first.locator(PRICE_SELECTOR_ALT).first,
            lambda: link.locator("xpath=ancestor::*[contains(@class,\"item\")]").first.locator(PRICE_SELECTOR_ALT).first,
        ]
        for get_price_el in strategies:
            try:
                price_el = get_price_el()
                price_el.wait_for(state="visible", timeout=PRICE_NEAR_LINK_MS)
                text = price_el.text_content() or ""
                parsed = self._price_parser.parse(text)
                if parsed is not None:
                    return parsed
            except Exception:
                continue
        return None

    def _to_absolute_url(self, href: str) -> str:
        if href.startswith("http"):
            return href
        base = (self.config["baseUrl"] or "").rstrip("/")
        return f"{base}{href}" if href.startswith("/") else f"{base}/{href}"

    def _normalize_and_validate_product_url(self, href: str) -> str | None:
        absolute = self._to_absolute_url(href)
        try:
            parsed = urlparse(absolute)
            path = (parsed.path or "").strip("/")
            segment = path.split("/")[0] if path else ""
            if not segment:
                return None
            if segment.lower() in NON_PRODUCT_PATHS:
                return None
            from urllib.parse import parse_qs, urlencode, urlunparse
            strip_params = ["_trksid", "_trkparms", "campid", "toolid", "mkevt", "mkcid"]
            q = parse_qs(parsed.query, keep_blank_values=True)
            for p in strip_params:
                q.pop(p, None)
            new_query = urlencode(q, doseq=True)
            full = urlunparse((parsed.scheme, parsed.netloc, parsed.path, "", new_query, ""))
            return full
        except Exception:
            return None

    def _go_to_next_page_if_present(self) -> bool:
        try:
            next_btn = self.resolve("pagination-next")
            if not next_btn.is_visible():
                return False
            next_btn.click()
            self.page.wait_for_load_state("domcontentloaded")
            return True
        except Exception:
            return False
