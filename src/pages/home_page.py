"""Home/search entry: search input and button; handles shipping dialog when present."""

import os
from pathlib import Path
import re

from playwright.sync_api import Locator, Page

from src.core.base_page import BasePage

DIALOG_APPEAR_MS = 2800
BUTTON_WAIT_MS = 1000
DIALOG_HIDE_MS = 2000
SEARCH_CLICK_TIMEOUT_MS = 6000

SHIPPING_DIALOG_TEXT = re.compile(r"where are you shipping to", re.I)


class HomePage(BasePage):
    def _get_shipping_dialog(self) -> Locator:
        return self.page.get_by_role("dialog").filter(has_text=SHIPPING_DIALOG_TEXT).first

    def _run_one_dismiss_pass(self) -> bool:
        def try_dismiss(label: str, action) -> bool:
            d = self._get_shipping_dialog()
            try:
                action()
                d.wait_for(state="hidden", timeout=DIALOG_HIDE_MS)
                print("[HomePage] Dismissed via", label)
                return True
            except Exception:
                return False

        current_dialog = self._get_shipping_dialog()
        close_btn = (
            current_dialog.locator('[aria-label="Close"]').first.or_(
                current_dialog.get_by_role("button", name=re.compile("close", re.I)).first
            )
        )
        if try_dismiss("close", lambda: (
            close_btn.wait_for(state="visible", timeout=BUTTON_WAIT_MS),
            close_btn.click(),
        )):
            return True

        confirm_btn = self._get_shipping_dialog().get_by_role("button", name=re.compile("confirm", re.I))
        if try_dismiss("confirm", lambda: (
            confirm_btn.wait_for(state="visible", timeout=BUTTON_WAIT_MS),
            confirm_btn.click(),
        )):
            return True

        if try_dismiss("Escape", lambda: self.page.keyboard.press("Escape")):
            return True
        return False

    def _is_shipping_dialog_visible(self) -> bool:
        d = self._get_shipping_dialog()
        try:
            d.wait_for(state="visible", timeout=400)
            return True
        except Exception:
            return False

    def dismiss_shipping_dialog_if_present(self) -> None:
        dialog = self._get_shipping_dialog()
        try:
            dialog.wait_for(state="visible", timeout=DIALOG_APPEAR_MS)
            visible = True
        except Exception:
            visible = False
        if not visible:
            print("[HomePage] Shipping dialog absent")
            return

        print("[HomePage] Shipping dialog found")
        print("[HomePage] Shipping dialog first pass: close, confirm, Escape")
        if self._run_one_dismiss_pass():
            return
        if not self._is_shipping_dialog_visible():
            return

        print("[HomePage] Shipping dialog second pass: close, confirm, Escape")
        if self._run_one_dismiss_pass():
            return
        if not self._is_shipping_dialog_visible():
            return

        screenshot_path = Path(os.getcwd()) / "reports" / "shipping-dialog-dismiss-failed.png"
        try:
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            self.page.screenshot(path=str(screenshot_path))
            print("[HomePage] Screenshot saved:", screenshot_path)
        except Exception as e:
            print("[HomePage] Could not save screenshot before throw", e)
        raise RuntimeError("Shipping dialog could not be dismissed")

    def goto(self, path: str = "/") -> None:
        target = path if path else "/"
        super().goto(target)
        self.dismiss_shipping_dialog_if_present()

    def _is_likely_interception_error(self, err: Exception) -> bool:
        msg = str(getattr(err, "message", err))
        lower = msg.lower()
        return (
            "intercept" in lower
            or "obscured" in lower
            or "covered" in lower
            or "blocked" in lower
            or "visibility" in lower
            or "outside of the viewport" in lower
            or "receiving pointer events" in lower
            or "timeout" in lower
        )

    def search(self, query: str) -> None:
        super().goto("/search")
        search_input = self.resolve("search-input")
        search_input.fill(query)
        self.dismiss_shipping_dialog_if_present()

        search_button = self.resolve("search-button")
        print("[HomePage] Search: first click attempt", {"timeoutMs": SEARCH_CLICK_TIMEOUT_MS})
        try:
            search_button.click(timeout=SEARCH_CLICK_TIMEOUT_MS)
            self.page.wait_for_load_state("domcontentloaded")
            return
        except Exception as first_error:
            if not self._is_likely_interception_error(first_error):
                raise
            print("[HomePage] Search click blocked by dialog or overlay; will dismiss and retry once")

        self.dismiss_shipping_dialog_if_present()
        print("[HomePage] Search: second dismiss attempt; second click attempt", {"timeoutMs": SEARCH_CLICK_TIMEOUT_MS})
        try:
            search_button.click(timeout=SEARCH_CLICK_TIMEOUT_MS)
            self.page.wait_for_load_state("domcontentloaded")
            return
        except Exception as second_error:
            print("[HomePage] Search click failed after retry; still blocked or timeout", second_error)
            raise RuntimeError(
                "Search button click failed (likely blocked by shipping dialog or overlay). See logs for details."
            ) from second_error
