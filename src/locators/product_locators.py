"""
Product detail page locator definitions (Tricentis Demo Web Shop / nopCommerce).
Each element has at least two alternative locators. Variants: native select, picker, clickable group.
"""

from src.models.types import LocatorRegistry

product_locators: LocatorRegistry = {
    "add-to-cart": [
        {"strategy": "css", "value": 'input[id^="add-to-cart-button"], .add-to-cart-button'},
        {"strategy": "role", "value": "Add to cart"},
        {"strategy": "role", "value": "Add to Cart"},
        {"strategy": "xpath", "value": '//input[@type="submit" and contains(@id,"add-to-cart")]'},
        {"strategy": "xpath", "value": '//input[@value="Add to cart"] | //button[contains(text(),"Add to cart")]'},
    ],
    "variant-selector": [
        {"strategy": "css", "value": "select[id*=\"product_attribute\"], select.attribute-select"},
        {"strategy": "xpath", "value": "//select[contains(@id,\"product_attribute\") or contains(@name,\"product_attribute\")]"},
    ],
    "variant-option": [
        {"strategy": "css", "value": "option:not([disabled])"},
        {"strategy": "xpath", "value": ".//option[not(@disabled)]"},
    ],
    "variant-picker-trigger": [
        {"strategy": "xpath", "value": "//*[@role=\"button\" and (contains(.,\"Select\") or contains(.,\"Choose\")) and (contains(.,\"Color\") or contains(.,\"Size\") or contains(.,\"Style\"))]"},
        {"strategy": "xpath", "value": "//button[contains(.,\"Select\") and (contains(.,\"Color\") or contains(.,\"Size\") or contains(.,\"Style\"))]"},
        {"strategy": "css", "value": '[aria-haspopup="listbox"]'},
        {"strategy": "xpath", "value": "//*[contains(@class,\"msku\") or contains(@class,\"variant\")][contains(.,\"Select\") and (contains(.,\"Color\") or contains(.,\"Size\") or contains(.,\"Style\"))]"},
    ],
    "variant-option-group": [
        {"strategy": "css", "value": ".x-msku__box, [data-testid=\"variant-group\"], .variant-option-group"},
        {"strategy": "xpath", "value": "//div[contains(@class,\"msku\") or contains(@class,\"variant\")][.//button or .//a]"},
    ],
}
