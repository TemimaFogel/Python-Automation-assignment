"""Aggregate locators from all pages; each key has at least two candidates."""

from src.models.types import LocatorRegistry
from src.locators.home_locators import home_locators
from src.locators.search_results_locators import search_results_locators
from src.locators.product_locators import product_locators
from src.locators.cart_locators import cart_locators


def _merge_registries(*registries: LocatorRegistry) -> LocatorRegistry:
    out: LocatorRegistry = {}
    for r in registries:
        out.update(r)
    return out


locator_registry: LocatorRegistry = _merge_registries(
    home_locators,
    search_results_locators,
    product_locators,
    cart_locators,
)
