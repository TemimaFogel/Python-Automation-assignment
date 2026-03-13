"""Product detail page: variants and Add to cart."""

import re
from typing import List

from playwright.sync_api import Locator, Page

from src.core.base_page import BasePage
from src.core.locator_resolver import LocatorResolver
from src.models.types import AppConfig
from src.utils.variant_selector import VariantSelector

OPTION_SELECTOR = "option:not([disabled])"
CLICKABLE_IN_GROUP = 'button, a[href="#"], a[role="button"], [role="button"]'

INVALID_PAGE_CHECK_MS = 2000
INVALID_PAGE_TEXTS = re.compile(r"we looked everywhere|(this )?page is missing|looks like this page is missing", re.I)
ADD_TO_CART_SUPPORT_CHECK_MS = 2000
ADD_TO_CART_SIGNAL_MS = 2200
ADD_TO_CART_CLICK_TIMEOUT_MS = 6000
VARIANT_OVERLAY_CHECK_MS = 800
VARIANT_OVERLAY_HIDE_MS = 1500
PICKER_OPTIONS_VISIBLE_MS = 2000
PICKER_CLOSE_MS = 2000

ADD_TO_CART_CONFIRMATION_TEXTS = re.compile(
    r"added to cart|added to your cart|added to your shopping cart|has been added to your shopping cart|item added|view cart|go to cart|view your cart|see cart|checkout",
    re.I,
)


class ProductPage(BasePage):
    def __init__(
        self,
        page: Page,
        locator_resolver: LocatorResolver,
        variant_selector: VariantSelector,
        config: AppConfig | None = None,
    ) -> None:
        super().__init__(page, locator_resolver, config)
        self._variant_selector = variant_selector

    def goto(self, url: str) -> None:
        super().goto(url)
        self.page.wait_for_load_state("domcontentloaded")

    def is_invalid_product_page(self) -> bool:
        el = self.page.get_by_text(INVALID_PAGE_TEXTS).first
        try:
            el.wait_for(state="visible", timeout=INVALID_PAGE_CHECK_MS)
            return True
        except Exception:
            return False

    def is_add_to_cart_supported(self) -> bool:
        loc = self.try_resolve("add-to-cart", {"timeoutMs": ADD_TO_CART_SUPPORT_CHECK_MS})
        if not loc:
            return False
        try:
            return loc.is_visible()
        except Exception:
            return False

    def get_product_page_variant(self) -> str:
        if not self.is_add_to_cart_supported():
            return "no-add-to-cart"
        variant_selects = self.try_resolve("variant-selector", {"timeoutMs": 800})
        if variant_selects and variant_selects.count() > 0:
            return "with-variants"
        picker_triggers = self.try_resolve("variant-picker-trigger", {"timeoutMs": 600})
        if picker_triggers and picker_triggers.count() > 0:
            return "with-variants"
        variant_groups = self.try_resolve("variant-option-group", {"timeoutMs": 800})
        if variant_groups and variant_groups.count() > 0:
            return "with-variants"
        return "direct-add"

    def select_random_variants(self) -> None:
        variant = self.get_product_page_variant()
        variant_label = "no-add-support" if variant == "no-add-to-cart" else variant
        print("[ProductPage] product variant detected:", variant_label)
        select_count = self._try_select_variants()
        if select_count > 0:
            print("[ProductPage] variant selection mode: select-based")
            self._wait_for_variant_stable()
            self._close_variant_overlay_if_open()
            return
        custom_used = self._try_custom_variant_pickers()
        if custom_used:
            print("[ProductPage] variant selection mode: custom-picker")
            self._wait_for_variant_stable()
            self._close_variant_overlay_if_open()
            return
        self._try_clickable_variant_groups()
        print("[ProductPage] variant selection mode: clickable-group")
        self._wait_for_variant_stable()
        self._close_variant_overlay_if_open()

    def _is_variant_overlay_open(self) -> bool:
        listbox = self.page.get_by_role("listbox").first
        try:
            listbox.wait_for(state="visible", timeout=VARIANT_OVERLAY_CHECK_MS)
            return True
        except Exception:
            pass
        option = self.page.locator('[role="option"]').first
        try:
            option.wait_for(state="visible", timeout=VARIANT_OVERLAY_CHECK_MS)
            return True
        except Exception:
            return False

    def _close_variant_overlay_if_open(self) -> None:
        if not self._is_variant_overlay_open():
            return
        print("[ProductPage] variant overlay detected/open")
        self.page.keyboard.press("Escape")
        try:
            self.page.get_by_role("listbox").first.wait_for(state="hidden", timeout=VARIANT_OVERLAY_HIDE_MS)
        except Exception:
            try:
                self.page.locator('[role="option"]').first.wait_for(state="hidden", timeout=VARIANT_OVERLAY_HIDE_MS)
            except Exception:
                pass
        if self._is_variant_overlay_open():
            try:
                self.page.mouse.click(10, 10)
            except Exception:
                pass
        print("[ProductPage] overlay/listbox closed via Escape / outside click")

    def _is_likely_interception_error(self, err: Exception) -> bool:
        msg = str(getattr(err, "message", err))
        lower = msg.lower()
        return "intercept" in lower or "obscured" in lower or "covered" in lower or "blocked" in lower or "timeout" in lower

    def click_add_to_cart(self) -> None:
        self._close_variant_overlay_if_open()
        add_to_cart = self.resolve("add-to-cart")
        if not add_to_cart.is_visible():
            raise RuntimeError("Add to cart button not visible. Product may be out of stock or require variant selection.")
        if not add_to_cart.is_enabled():
            raise RuntimeError("Add to cart button is disabled. Select required variants or check availability.")
        try:
            add_to_cart.click(timeout=ADD_TO_CART_CLICK_TIMEOUT_MS)
            return
        except Exception as first_error:
            if not self._is_likely_interception_error(first_error):
                raise
            print("[ProductPage] Add to cart click blocked (variant overlay?); closing overlay and retrying")
        self._close_variant_overlay_if_open()
        print("[ProductPage] retrying Add to cart after picker cleanup")
        try:
            add_to_cart.click(timeout=ADD_TO_CART_CLICK_TIMEOUT_MS)
            return
        except Exception as second_error:
            print("[ProductPage] Add to cart failed after retry; final failure reason:", str(second_error))
            raise RuntimeError(
                "Add to cart click failed (likely blocked by variant overlay). See logs for overlay cleanup and retry."
            ) from second_error

    def did_add_to_cart_succeed(self) -> bool:
        def try_green_notification() -> bool:
            notification = (
                self.page.locator(".bar-notification.success, .bar-notification")
                .filter(has_text=re.compile(r"has been added to your shopping cart|added to your shopping cart|added to cart", re.I))
                .first
            )
            try:
                notification.wait_for(state="visible", timeout=ADD_TO_CART_SIGNAL_MS)
                return True
            except Exception:
                return False

        def try_confirmation_text() -> bool:
            el = self.page.get_by_text(ADD_TO_CART_CONFIRMATION_TEXTS).first
            try:
                el.wait_for(state="visible", timeout=ADD_TO_CART_SIGNAL_MS)
                return True
            except Exception:
                return False

        def try_cart_badge() -> bool:
            badge = self.page.locator(".cart-qty, a[href*=\"/cart\"]").first
            try:
                badge.wait_for(state="visible", timeout=ADD_TO_CART_SIGNAL_MS)
                text = (badge.text_content() or "").strip()
                num_str = re.sub(r"\D", "", text)
                num = int(num_str) if num_str else 0
                return num >= 1
            except Exception:
                return False

        def try_post_add_cart_cta() -> bool:
            cta = (
                self.page.get_by_role("link", name=re.compile(r"view cart|go to cart", re.I))
                .or_(self.page.get_by_role("button", name=re.compile(r"view cart|go to cart", re.I)))
                .first
            )
            try:
                cta.wait_for(state="visible", timeout=ADD_TO_CART_SIGNAL_MS)
                return True
            except Exception:
                return False

        def try_mini_cart() -> bool:
            panel = (
                self.page.get_by_role("dialog")
                .or_(self.page.locator('[class*="mini-cart"], [class*="interstitial"], [class*="added"]'))
                .filter(has_text=re.compile(r"view cart|go to cart|added to cart|checkout", re.I))
                .first
            )
            try:
                panel.wait_for(state="visible", timeout=ADD_TO_CART_SIGNAL_MS)
                return True
            except Exception:
                return False

        if try_green_notification():
            print("[ProductPage] add-to-cart success: green notification")
            return True
        if try_confirmation_text():
            print("[ProductPage] add-to-cart success: confirmation text")
            return True
        if try_cart_badge():
            print("[ProductPage] add-to-cart success: cart badge")
            return True
        if try_post_add_cart_cta():
            print("[ProductPage] add-to-cart success: post-add cart CTA")
            return True
        if try_mini_cart():
            print("[ProductPage] add-to-cart success: mini-cart/interstitial")
            return True
        print("[ProductPage] add-to-cart: no success signal matched")
        return False

    def _try_custom_variant_pickers(self) -> bool:
        triggers = self.try_resolve("variant-picker-trigger", {"timeoutMs": 1200})
        if not triggers:
            return False
        count = triggers.count()
        if count == 0:
            return False
        any_selected = False
        for i in range(count):
            trigger = triggers.nth(i)
            picker_label = f"picker-{i}"
            try:
                trigger_text = (trigger.text_content() or "").strip()
                if re.search(r"color", trigger_text, re.I):
                    picker_label = "Color"
                elif re.search(r"size", trigger_text, re.I):
                    picker_label = "Size"
                elif re.search(r"style", trigger_text, re.I):
                    picker_label = "Style"
                print("[ProductPage] custom required picker detected:", picker_label)
                trigger.click()
                print("[ProductPage] opened picker:", picker_label)
            except Exception:
                continue
            listbox = self.page.get_by_role("listbox").first
            options_loc = self.page.get_by_role("option")
            try:
                listbox.wait_for(state="visible", timeout=PICKER_OPTIONS_VISIBLE_MS)
            except Exception:
                try:
                    options_loc.first.wait_for(state="visible", timeout=PICKER_OPTIONS_VISIBLE_MS)
                except Exception:
                    print("[ProductPage] picker options did not appear", {"pickerLabel": picker_label})
                    self.page.keyboard.press("Escape")
                    continue
            option_count = options_loc.count()
            chosen_text = ""
            chosen_index = -1
            for k in range(option_count):
                opt = options_loc.nth(k)
                if not opt.is_visible():
                    continue
                try:
                    if opt.get_attribute("aria-disabled") == "true":
                        continue
                except Exception:
                    pass
                text = (opt.text_content() or "").strip()
                if self._variant_selector.is_custom_option_invalid(text):
                    continue
                chosen_text = text
                chosen_index = k
                break
            if chosen_index < 0 or chosen_text == "":
                print("[ProductPage] no valid option in picker", {"pickerLabel": picker_label})
                self.page.keyboard.press("Escape")
                continue
            try:
                options_loc.nth(chosen_index).click()
                any_selected = True
                print("[ProductPage] selected first valid option:", chosen_text)
            except Exception as err:
                print("[ProductPage] picker option click failed", {"pickerLabel": picker_label, "chosenText": chosen_text, "error": str(err)})
                self.page.keyboard.press("Escape")
                continue
            try:
                listbox.wait_for(state="hidden", timeout=PICKER_CLOSE_MS)
            except Exception:
                try:
                    options_loc.first.wait_for(state="hidden", timeout=PICKER_CLOSE_MS)
                except Exception:
                    self.page.keyboard.press("Escape")
            print("[ProductPage] picker closed successfully")
        return any_selected

    def _try_select_variants(self) -> int:
        try:
            variant_selects = self.resolve("variant-selector")
        except Exception:
            return 0
        count = variant_selects.count()
        if count == 0:
            return 0
        for i in range(count):
            select = variant_selects.nth(i)
            available = self._get_available_select_options(select)
            if not available:
                continue
            chosen = self._variant_selector.pick_first(available)
            if chosen == "":
                continue
            try:
                select.select_option(value=chosen)
            except Exception:
                try:
                    select.select_option(label=chosen)
                except Exception as err:
                    print("[ProductPage] Variant select option failed", {"groupIndex": i, "chosen": chosen, "error": str(err)})
                    continue
            print("[ProductPage] selected first valid option for group", {"groupIndex": i, "chosen": chosen})
        return count

    def _try_clickable_variant_groups(self) -> bool:
        try:
            groups = self.resolve("variant-option-group")
        except Exception:
            return False
        group_count = groups.count()
        if group_count == 0:
            return False
        any_selected = False
        for g in range(group_count):
            group = groups.nth(g)
            clickables = group.locator(CLICKABLE_IN_GROUP)
            n = clickables.count()
            available: List[dict] = []
            for i in range(n):
                el = clickables.nth(i)
                try:
                    if not el.is_visible() or not el.is_enabled():
                        continue
                except Exception:
                    continue
                text = (el.text_content() or "").strip()
                if self._variant_selector.is_placeholder_label(text):
                    continue
                if text:
                    available.append({"text": text, "index": i})
            if not available:
                continue
            chosen = self._variant_selector.pick_first([a["text"] for a in available])
            if chosen == "":
                continue
            idx = next((i for i, a in enumerate(available) if a["text"] == chosen), -1)
            if idx == -1:
                continue
            try:
                clickables.nth(available[idx]["index"]).click()
                any_selected = True
                print("[ProductPage] selected first valid option for group", {"groupIndex": g, "chosen": chosen})
            except Exception as err:
                print("[ProductPage] Variant option click failed", {"groupIndex": g, "chosen": chosen, "error": str(err)})
        return any_selected

    def _wait_for_variant_stable(self) -> None:
        self.page.wait_for_load_state("domcontentloaded")

    def _get_available_select_options(self, select: Locator) -> List[str]:
        options = select.locator(OPTION_SELECTOR)
        n = options.count()
        values: List[str] = []
        for i in range(n):
            opt = options.nth(i)
            value = opt.get_attribute("value")
            label = (opt.text_content() or "").strip()
            if self._variant_selector.is_placeholder_label(label):
                continue
            if value and value.strip():
                values.append(value.strip())
            elif label:
                values.append(label)
        return values
