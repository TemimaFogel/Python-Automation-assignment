"""Cart page: navigate to cart and read total. Assertion is done in ShoppingService."""

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from playwright.sync_api import Locator, Page

from src.core.base_page import BasePage
from src.core.locator_resolver import LocatorResolver
from src.config import get_config
from src.models.types import AppConfig
from src.utils.price_parser import PriceParser

INVALID_CART_PAGE_MS = 2000
INVALID_CART_PAGE_TEXTS = re.compile(r"we looked everywhere|(this )?page is missing|looks like this page is missing", re.I)
CART_CAPTCHA_URL_PATTERN = re.compile(r"splashui/captcha|captcha|verification|challenge", re.I)
CART_CAPTCHA_PAGE_TEXTS = re.compile(r"verify you're (human|not a bot)|complete the security check|captcha|confirm you are human", re.I)
CART_CAPTCHA_CHECK_MS = 1500
CART_NAV_TRY_MS = 2500
CART_CLICK_TIMEOUT_MS = 4000
CART_FALLBACK_PATH = "/cart"
CART_HREF_PATTERN = re.compile(r"cart", re.I)

PRICE_CHILD_SELECTORS = [
    ".ux-textspans--BOLD",
    "[class*=\"price\"]",
    "[class*=\"amount\"]",
    "[class*=\"value\"]",
    "span[class*=\"textspans\"]",
    "span[class*=\"ux-textspans\"]",
    "span",
    "strong",
]
PRICE_CHILD_TRY_MS = 600
DEBUG_LOG_MAX_LEN = 200
LABEL_ONLY_PATTERN = re.compile(r"^\s*(subtotal|total)\s*$", re.I)
HAS_DIGIT = re.compile(r"\d")
LABEL_ANCHOR_ORDER = ["Subtotal", "Item (1)", "Total"]
LABEL_ANCHOR_TRY_MS = 800
DEMO_WEB_SHOP_HOST = re.compile(r"demowebshop\.tricentis\.com", re.I)


class CartPage(BasePage):
    def __init__(
        self,
        page: Page,
        locator_resolver: LocatorResolver,
        price_parser: PriceParser,
        config: Optional[AppConfig] = None,
    ) -> None:
        super().__init__(page, locator_resolver, config or get_config())
        self._price_parser = price_parser

    def goto(self, path: str = "") -> None:
        post_add = self.try_resolve("cart-link-post-add", {"timeoutMs": CART_NAV_TRY_MS})
        if post_add:
            self._navigate_via_link_or_click(post_add, "post-add cart CTA")
            self._cart_page_loaded_checkpoint()
            return
        header_cart = self.try_resolve("cart-link-header", {"timeoutMs": CART_NAV_TRY_MS})
        if header_cart:
            self._navigate_via_link_or_click(header_cart, "header cart link")
            self._cart_page_loaded_checkpoint()
            return
        print("[CartPage] cart navigation: direct URL fallback", {"path": CART_FALLBACK_PATH})
        super().goto(CART_FALLBACK_PATH)
        self.page.wait_for_load_state("domcontentloaded")
        self._cart_page_loaded_checkpoint()

    def _cart_page_loaded_checkpoint(self) -> None:
        url = self.page.url
        print("[CartPage] cart page loaded", {"url": url})
        try:
            reports = Path(os.getcwd()) / "reports"
            reports.mkdir(parents=True, exist_ok=True)
            self.page.screenshot(path=str(reports / "cart-page-loaded.png"))
        except Exception:
            pass
        self._log_valid_cart_reached()

    def _navigate_via_link_or_click(self, link_or_button: Locator, strategy_label: str) -> None:
        try:
            href = link_or_button.get_attribute("href")
        except Exception:
            href = None
        if href and href.strip() and CART_HREF_PATTERN.search(href):
            from urllib.parse import urljoin
            url = href if href.startswith("http") else urljoin(self.config["baseUrl"], href)
            self.page.goto(url)
            self.page.wait_for_load_state("domcontentloaded")
            print("[CartPage] cart navigation:", strategy_label, "via href")
            return
        link_or_button.scroll_into_view_if_needed()
        link_or_button.click(timeout=CART_CLICK_TIMEOUT_MS)
        self.page.wait_for_load_state("domcontentloaded")
        print("[CartPage] cart navigation:", strategy_label, "via click")

    def _log_valid_cart_reached(self) -> None:
        invalid = self.is_invalid_cart_page()
        captcha = self.is_captcha_or_verification_page()
        valid = not invalid and not captcha
        variant = "captcha" if captcha else ("invalid" if invalid else "real")
        print("[CartPage] cart variant", {"variant": variant, "validForAmountExtraction": valid})

    def is_captcha_or_verification_page(self) -> bool:
        url = self.page.url
        if CART_CAPTCHA_URL_PATTERN.search(url):
            print("[CartPage] captcha/verification page detected (URL)", {"url": url})
            return True
        el = self.page.get_by_text(CART_CAPTCHA_PAGE_TEXTS).first
        try:
            el.wait_for(state="visible", timeout=CART_CAPTCHA_CHECK_MS)
            print("[CartPage] captcha/verification page detected (content)")
            return True
        except Exception:
            return False

    def is_invalid_cart_page(self) -> bool:
        el = self.page.get_by_text(INVALID_CART_PAGE_TEXTS).first
        try:
            el.wait_for(state="visible", timeout=INVALID_CART_PAGE_MS)
            return True
        except Exception:
            return False

    def _log_cart_page_dom_diagnostics(self) -> None:
        url = self.page.url
        print("[CartPage] cart DOM diagnostics: url", {"url": url})
        subtotal_loc = self.page.locator("[data-test-id=\"SUBTOTAL\"]")
        item_total_loc = self.page.locator("[data-test-id=\"ITEM_TOTAL\"]")
        subtotal_count = subtotal_loc.count()
        item_total_count = item_total_loc.count()
        print("[CartPage] cart DOM diagnostics: data-test-id presence", {"hasSubtotal": subtotal_count > 0, "subtotalCount": subtotal_count, "hasItemTotal": item_total_count > 0, "itemTotalCount": item_total_count})
        if subtotal_count > 0:
            text = (subtotal_loc.first.text_content() or "").strip()
            print("[CartPage] cart DOM diagnostics: SUBTOTAL textContent", {"text": text})
        if item_total_count > 0:
            text = (item_total_loc.first.text_content() or "").strip()
            print("[CartPage] cart DOM diagnostics: ITEM_TOTAL textContent", {"text": text})
        iframe_count = self.page.locator("iframe").count()
        print("[CartPage] cart DOM diagnostics: iframes", {"iframeCount": iframe_count, "hasIframes": iframe_count > 0})
        body_snippet = self.page.evaluate("""() => {
          const raw = document.body?.innerText ?? '';
          const idx = raw.indexOf('Order summary');
          if (idx < 0) return null;
          const start = Math.max(0, idx - 80);
          const end = Math.min(raw.length, idx + 120);
          return raw.slice(start, end);
        }""")
        print("[CartPage] cart DOM diagnostics: snippet around \"Order summary\"", {"present": body_snippet is not None, "snippet": body_snippet})

    def get_cart_total(self) -> float:
        if self.is_captcha_or_verification_page():
            raise RuntimeError("Blocked by captcha or verification page while opening cart")
        if self.is_invalid_cart_page():
            raise RuntimeError("Cart page is invalid or missing")
        self._log_cart_page_dom_diagnostics()
        from_demo = self._try_read_amount_demo_web_shop_cart_table()
        if from_demo is not None:
            return from_demo
        from_subtotal_amount = self._try_read_amount("cart-subtotal-amount")
        if from_subtotal_amount is not None:
            return from_subtotal_amount
        from_subtotal = self._try_read_amount("cart-subtotal")
        if from_subtotal is not None:
            return from_subtotal
        from_total_amount = self._try_read_amount("cart-total-amount")
        if from_total_amount is not None:
            return from_total_amount
        from_total = self._try_read_amount("cart-total")
        if from_total is not None:
            return from_total
        from_label = self._try_read_amount_label_anchored()
        if from_label is not None:
            return from_label
        raise RuntimeError("Could not read or parse cart total (tried demo-web-shop table, subtotal, total, and label-anchored). See logs for raw text that failed to parse.")

    def _try_read_amount_demo_web_shop_cart_table(self) -> Optional[float]:
        base_url = self.config.get("baseUrl") or ""
        if not DEMO_WEB_SHOP_HOST.search(base_url) and not DEMO_WEB_SHOP_HOST.search(self.page.url):
            return None

        def log(path: str, raw: Optional[str], parsed: Optional[float]) -> None:
            print("[CartPage] cart extraction:", path, {"raw": raw, "parsed": parsed})

        def try_parse(raw: Optional[str], path: str) -> Optional[float]:
            if not raw or not raw.strip():
                return None
            parsed = self._price_parser.parse(raw.strip())
            log(path, raw.strip(), parsed)
            return parsed

        order_total_locators = [
            lambda: self.page.locator(".cart-footer .totals .order-total strong").first,
            lambda: self.page.locator(".totals .order-total .order-total-value, .order-total strong").first,
            lambda: self.page.locator("tr.order-total td.cart-total-right, tr.order-total .product-price").first,
        ]
        for get_loc in order_total_locators:
            loc = get_loc()
            try:
                loc.wait_for(state="visible", timeout=800)
                text = (loc.text_content() or "").strip()
                parsed = try_parse(text, "demo-web-shop order total")
                if parsed is not None:
                    return parsed
            except Exception:
                continue
        subtotal_cells = self.page.locator("#shopping-cart-form td.product-subtotal, table.cart td.product-subtotal")
        try:
            first = subtotal_cells.first
            first.wait_for(state="visible", timeout=800)
            text = (first.text_content() or "").strip()
            parsed = try_parse(text, "demo-web-shop cart table subtotal")
            if parsed is not None:
                return parsed
        except Exception:
            pass
        scraped = self.page.evaluate("""() => {
          const candidates = [];
          const pushText = (el) => {
            if (!el) return;
            const t = (el.textContent || '').trim();
            if (t && /\\d/.test(t) && /[\\d.,]+/.test(t)) candidates.push(t);
          };
          document.querySelectorAll('.totals .cart-total-right, .totals td, tr.order-total td').forEach(el => pushText(el));
          document.querySelectorAll('td.product-subtotal, .product-subtotal').forEach(el => pushText(el));
          document.querySelectorAll('#shopping-cart-form table td, table.cart td').forEach(el => {
            const t = (el.textContent || '').trim();
            if (/^\\s*\\$?\\s*[\\d,]+\\.?\\d*\\s*$/.test(t) || /^\\s*[\\d,]+\\.?\\d*\\s*$/.test(t)) candidates.push(t);
          });
          return candidates;
        }""")
        for raw in scraped or []:
            parsed = self._price_parser.parse(raw)
            if parsed is not None:
                log("demo-web-shop scraped table/totals cell", raw, parsed)
                return parsed
        print("[CartPage] cart extraction: no cart amount found (demo-web-shop table path)")
        return None

    def _try_read_amount_label_anchored(self) -> Optional[float]:
        def log_info(msg: str, data: Optional[Dict[str, Any]] = None) -> None:
            print("[CartPage] label-anchored:", msg, data or "")

        for label in LABEL_ANCHOR_ORDER:
            label_el = self.page.get_by_text(label, exact=False).first
            try:
                label_el.wait_for(state="visible", timeout=LABEL_ANCHOR_TRY_MS)
            except Exception:
                log_info("label not found", {"label": label})
                continue
            log_info("label found", {"label": label})
            diagnostic = label_el.evaluate("""(node) => {
              const labelText = (node.textContent || '').trim();
              const row = node.closest('tr') || node.closest('[class*="row"]') || node.parentElement;
              const container = (row || node);
              const containerText = (container.textContent || '').trim();
              const siblingDescendantTexts = [];
              for (const child of Array.from(container.children)) {
                siblingDescendantTexts.push((child.textContent || '').trim());
              }
              if (container.nextElementSibling) {
                siblingDescendantTexts.push((container.nextElementSibling.textContent || '').trim());
              }
              let chosenRaw = null;
              let chosenFrom = null;
              if (containerText) {
                const currencyLike = /(?:ILS|GBP|USD|EUR|\\$|€|£)\\s*[\\d,.]+/.exec(containerText);
                if (currencyLike) {
                  chosenRaw = currencyLike[0].trim();
                  chosenFrom = 'row';
                }
              }
              if (!chosenRaw) {
                for (const t of siblingDescendantTexts) {
                  if (t && t !== labelText && /\\d/.test(t) && /(?:ILS|GBP|USD|EUR|\\$|€|£)/.test(t)) {
                    const match = /(?:ILS|GBP|USD|EUR)\\s*[\\d,.]+|[\\$€£]\\s*[\\d,.]+/.exec(t);
                    chosenRaw = match ? match[0].trim() : t;
                    chosenFrom = 'sibling';
                    break;
                  }
                }
              }
              return { labelText, containerText, siblingDescendantTexts, chosenRaw, chosenFrom };
            }""")
            log_info("matched label/container text", {"label": label, "labelText": diagnostic.get("labelText"), "containerText": diagnostic.get("containerText")})
            log_info("nearby sibling/descendant texts scanned", {"label": label, "texts": diagnostic.get("siblingDescendantTexts")})
            log_info("exact raw text chosen for parsing", {"label": label, "chosenRaw": diagnostic.get("chosenRaw"), "chosenFrom": diagnostic.get("chosenFrom")})
            chosen_raw = diagnostic.get("chosenRaw")
            if chosen_raw:
                parsed = self._price_parser.parse(chosen_raw)
                log_info("parsed value", {"label": label, "chosenRaw": chosen_raw, "parsed": parsed})
                print("[CartPage] tryReadAmount", {"source": "label-anchored-row", "label": label, "raw": chosen_raw, "parsed": parsed})
                if parsed is not None:
                    log_info("label-anchored fallback used", {"label": label, "raw": chosen_raw, "parsed": parsed})
                    return parsed
        log_info("no label yielded parseable amount", {"labelsTried": LABEL_ANCHOR_ORDER})
        print("[CartPage] tryReadAmount", {"source": "label-anchored-row", "label": "(none matched)", "raw": None, "parsed": None})
        return None

    def _try_read_amount(self, element_key: str) -> Optional[float]:
        def truncate(s: str) -> str:
            return s[:DEBUG_LOG_MAX_LEN] + "…" if len(s) > DEBUG_LOG_MAX_LEN else s

        is_dedicated = element_key.endswith("-amount")

        def log(source: str, raw: Optional[str], parsed: Optional[float], selector: Optional[str] = None) -> None:
            payload: Dict[str, Any] = {"elementKey": element_key, "source": "dedicated-amount" if (source == "container" and is_dedicated) else source, "raw": raw, "parsed": parsed}
            if selector:
                payload["selector"] = selector
            print("[CartPage] tryReadAmount", payload)
            if parsed is None and raw:
                print("[CartPage] parse failed; raw text that failed to parse:", truncate(raw))

        try:
            container = self.resolve(element_key)
        except Exception:
            log("container", None, None)
            return None

        if is_dedicated:
            direct_text = (container.text_content() or "").strip()
            direct_parsed = self._price_parser.parse(direct_text)
            log("dedicated-amount", direct_text, direct_parsed)
            if direct_parsed is not None:
                return direct_parsed

        for child_sel in PRICE_CHILD_SELECTORS:
            child = container.locator(child_sel).first
            try:
                child.wait_for(state="visible", timeout=PRICE_CHILD_TRY_MS)
            except Exception:
                continue
            child_text = (child.text_content() or "").strip()
            parsed = self._price_parser.parse(child_text)
            log("child", child_text, parsed, child_sel)
            if parsed is not None:
                return parsed

        container_text = (container.text_content() or "").strip()
        is_label_only = bool(LABEL_ONLY_PATTERN.search(container_text)) or (len(container_text) < 20 and not HAS_DIGIT.search(container_text))
        if is_label_only:
            parent = container.locator("xpath=..")
            for child_sel in PRICE_CHILD_SELECTORS:
                sibling = parent.locator(child_sel).first
                try:
                    sibling.wait_for(state="visible", timeout=PRICE_CHILD_TRY_MS)
                except Exception:
                    continue
                text = (sibling.text_content() or "").strip()
                parsed = self._price_parser.parse(text)
                log("child", text, parsed, f"parent>>{child_sel}")
                if parsed is not None:
                    return parsed

        parsed = self._price_parser.parse(container_text)
        log("container", container_text, parsed)
        return parsed
