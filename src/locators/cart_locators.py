"""Cart page locators: subtotal/total and cart navigation links."""

from src.models.types import LocatorRegistry, LocatorCandidate

CART_SUBTOTAL_AMOUNT_CANDIDATES: list[LocatorCandidate] = [
    {"strategy": "css", "value": "#shopping-cart-form td.product-subtotal, table.cart td.product-subtotal"},
    {"strategy": "xpath", "value": "//table[contains(@class,\"cart\")]//td[contains(@class,\"product-subtotal\")]"},
    {"strategy": "css", "value": ".cart td.subtotal, .shopping-cart-page .product-subtotal"},
    {"strategy": "css", "value": ".order-totals-table .cart-total-right, #order-totals-table td.cart-total-right"},
    {"strategy": "xpath", "value": "//*[contains(.,\"Subtotal\") or contains(.,\"Order Total\")]/following-sibling::*[contains(@class,\"total\") or contains(.,\"$\")]"},
    {"strategy": "xpath", "value": "//table[contains(@class,\"order-totals\")]//td[contains(@class,\"cart-total\")]"},
    {"strategy": "css", "value": ".order-total .cart-total-right, [class*=\"order-total\"]"},
]

CART_TOTAL_AMOUNT_CANDIDATES: list[LocatorCandidate] = [
    {"strategy": "css", "value": ".cart-footer .totals .order-total strong, .totals .order-total .order-total-value"},
    {"strategy": "xpath", "value": "//tr[contains(@class,\"order-total\")]//span[contains(@class,\"product-price\")]"},
    {"strategy": "css", "value": ".order-totals-table .order-total .cart-total-right, #order-totals-table .order-total"},
    {"strategy": "xpath", "value": "//tr[contains(@class,\"order-total\")]//*[contains(@class,\"cart-total\") or contains(.,\"$\")]"},
    {"strategy": "xpath", "value": "//*[contains(.,\"Order Total\")]/following-sibling::*[contains(@class,\"total\")]"},
    {"strategy": "css", "value": ".order-total .cart-total-right, [class*=\"order-total\"]"},
]

cart_locators: LocatorRegistry = {
    "cart-subtotal-amount": CART_SUBTOTAL_AMOUNT_CANDIDATES,
    "cart-total-amount": CART_TOTAL_AMOUNT_CANDIDATES,
    "cart-link-post-add": [
        {"strategy": "role", "value": "Shopping cart"},
        {"strategy": "xpath", "value": "//a[contains(text(),\"Shopping cart\") or contains(text(),\"View cart\")]"},
        {"strategy": "css", "value": 'a[href*="/cart"]'},
    ],
    "cart-link-header": [
        {"strategy": "css", "value": 'a[href*="/cart"]'},
        {"strategy": "xpath", "value": "//a[contains(@href,\"/cart\") and contains(.,\"cart\")]"},
        {"strategy": "role", "value": "Shopping cart"},
    ],
    "cart-subtotal": [
        {"strategy": "css", "value": ".order-totals-table .cart-total-right, #order-totals-table td.cart-total-right"},
        {"strategy": "xpath", "value": "//table[contains(@class,\"order-totals\")]//td[contains(@class,\"cart-total\")]"},
        {"strategy": "css", "value": ".cart_total_price .cart_total, #cart_info_table .cart_total, [class*=\"cart_total\"]"},
        {"strategy": "xpath", "value": "//*[contains(.,\"Subtotal\") or contains(.,\"Total\")]/following-sibling::*[contains(.,\"$\") or contains(.,\"Rs.\")]"},
        {"strategy": "css", "value": "[data-testid=\"cart-summary\"] [class*=\"subtotal\"], .ux-summary__row [class*=\"subtotal\"], [class*=\"order-summary\"] [class*=\"subtotal\"]"},
        {"strategy": "css", "value": "[data-testid=\"cart-subtotal\"] .ux-textspans--BOLD, .cart-summary-subtotal .ux-textspans--BOLD, [data-testid=\"cart-subtotal\"] [class*=\"price\"]"},
        {"strategy": "css", "value": "[data-testid=\"cart-subtotal\"] [class*=\"amount\"], [data-testid=\"cart-subtotal\"] [class*=\"value\"], .cart-summary-subtotal [class*=\"price\"], .cart-summary-subtotal [class*=\"amount\"]"},
        {"strategy": "xpath", "value": "//*[contains(.,\"Subtotal\")]/following-sibling::*//*[contains(.,\"$\") or contains(.,\"€\") or contains(.,\"£\")]"},
        {"strategy": "xpath", "value": "//*[contains(@class,\"subtotal\") or contains(.,\"Subtotal\")]/ancestor::*[contains(@class,\"summary\") or contains(@class,\"row\")][1]//*[contains(.,\"$\") or contains(.,\"€\") or contains(.,\"£\")]"},
        {"strategy": "xpath", "value": "//*[contains(.,\"Subtotal\")]/following-sibling::*[1][.//*[contains(@class,\"BOLD\") or contains(@class,\"price\") or contains(@class,\"amount\")]]"},
        {"strategy": "xpath", "value": "//*[contains(@class,\"subtotal\") or contains(.,\"Subtotal\")]/ancestor::*[contains(@class,\"summary\") or contains(@class,\"row\")][1]//*[contains(@class,\"BOLD\") or contains(@class,\"price\") or contains(@class,\"amount\")]"},
        {"strategy": "xpath", "value": "//*[contains(text(),\"Subtotal\")]/following-sibling::*//*[contains(@class,\"price\") or contains(@class,\"amount\") or contains(@class,\"value\") or contains(@class,\"BOLD\")]"},
        {"strategy": "xpath", "value": "//div[contains(@class,\"subtotal\") or contains(@class,\"summary\")]//*[contains(@class,\"price\") or contains(@class,\"amount\") or contains(@class,\"value\")]"},
        {"strategy": "css", "value": "[data-testid=\"cart-subtotal\"], .cart-summary-subtotal, .subtotal"},
        {"strategy": "xpath", "value": "//span[contains(@class,\"subtotal\") or contains(text(),\"Subtotal\")]/.."},
    ],
    "cart-total": [
        {"strategy": "css", "value": ".order-totals-table .order-total .cart-total-right, .order-total .cart-total-right"},
        {"strategy": "xpath", "value": "//tr[contains(@class,\"order-total\")]//*[contains(@class,\"cart-total\")]"},
        {"strategy": "css", "value": ".cart_total_price .cart_total, #cart_info_table .cart_total, [class*=\"cart_total\"]"},
        {"strategy": "xpath", "value": "//*[contains(.,\"Total\") and not(contains(.,\"Subtotal\"))]/following-sibling::*[contains(.,\"$\") or contains(.,\"Rs.\")]"},
        {"strategy": "css", "value": "[data-testid=\"cart-summary\"] [class*=\"total\"], .ux-summary__row [class*=\"total\"], [class*=\"order-summary\"] [class*=\"total\"]"},
        {"strategy": "css", "value": "[data-testid=\"cart-total\"] .ux-textspans--BOLD, .cart-summary-total .ux-textspans--BOLD, [data-testid=\"cart-total\"] [class*=\"price\"]"},
        {"strategy": "css", "value": "[data-testid=\"cart-total\"] [class*=\"amount\"], [data-testid=\"cart-total\"] [class*=\"value\"], .cart-summary-total [class*=\"price\"], .cart-summary-total [class*=\"amount\"]"},
        {"strategy": "xpath", "value": "//*[contains(.,\"Total\") and not(contains(.,\"Subtotal\"))]/following-sibling::*//*[contains(.,\"$\") or contains(.,\"€\") or contains(.,\"£\")]"},
        {"strategy": "xpath", "value": "//*[contains(@class,\"total\") and not(contains(@class,\"subtotal\"))]/ancestor::*[contains(@class,\"summary\") or contains(@class,\"row\")][1]//*[contains(.,\"$\") or contains(.,\"€\") or contains(.,\"£\")]"},
        {"strategy": "xpath", "value": "//*[contains(.,\"Total\") and not(contains(.,\"Subtotal\"))]/following-sibling::*[1][.//*[contains(@class,\"BOLD\") or contains(@class,\"price\")]]"},
        {"strategy": "xpath", "value": "//*[contains(@class,\"total\") and not(contains(@class,\"subtotal\"))]/ancestor::*[contains(@class,\"summary\") or contains(@class,\"row\")][1]//*[contains(@class,\"BOLD\") or contains(@class,\"price\") or contains(@class,\"amount\")]"},
        {"strategy": "xpath", "value": "//*[contains(text(),\"Total\") and not(contains(text(),\"Subtotal\"))]/following-sibling::*//*[contains(@class,\"price\") or contains(@class,\"amount\") or contains(@class,\"value\") or contains(@class,\"BOLD\")]"},
        {"strategy": "xpath", "value": "//div[contains(@class,\"total\") and not(contains(@class,\"subtotal\"))]//*[contains(@class,\"price\") or contains(@class,\"amount\") or contains(@class,\"value\")]"},
        {"strategy": "css", "value": "[data-testid=\"cart-total\"], .cart-summary-total, .total"},
        {"strategy": "xpath", "value": "//span[contains(@class,\"total\") or contains(text(),\"Total\")]/.."},
    ],
    "cart-container": [
        {"strategy": "css", "value": ".cart-container, #mainContent, main"},
        {"strategy": "xpath", "value": "//main[contains(@class,\"cart\") or contains(@id,\"main\")]"},
    ],
}
