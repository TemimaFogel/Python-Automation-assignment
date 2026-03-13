"""
Search results page locator definitions (Tricentis Demo Web Shop / nopCommerce).
Each element has at least two alternative locators.
"""

from src.models.types import LocatorRegistry

search_results_locators: LocatorRegistry = {
    "price-filter-min": [
        {"strategy": "css", "value": 'input[name*="Price"][name*="From"], input[id*="minPrice"]'},
        {"strategy": "xpath", "value": '//input[contains(@name,"From") or contains(@id,"minPrice")]'},
    ],
    "price-filter-max": [
        {"strategy": "css", "value": 'input[name*="Price"][name*="To"], input[id*="maxPrice"]'},
        {"strategy": "xpath", "value": '//input[contains(@name,"To") or contains(@id,"maxPrice")]'},
    ],
    "product-cards": [
        {"strategy": "css", "value": ".item-box, .product-item"},
        {"strategy": "css", "value": ".product-grid .item-box"},
        {"strategy": "xpath", "value": '//div[contains(@class,"item-box") or contains(@class,"product-item")]'},
    ],
    "product-link": [
        {"strategy": "css", "value": ".item-box .product-title a, .product-item h2 a"},
        {"strategy": "xpath", "value": ".//h2/a | .//*[contains(@class,\"product-title\")]//a"},
    ],
    "product-price": [
        {"strategy": "css", "value": ".item-box .price, .product-item .price, .prices .actual-price"},
        {"strategy": "xpath", "value": ".//*[contains(@class,\"price\")]"},
    ],
    "pagination-next": [
        {"strategy": "css", "value": 'a[rel="next"], .pager .next-page a'},
        {"strategy": "xpath", "value": '//a[contains(text(),"Next") or contains(@class,"next-page")]'},
    ],
}
