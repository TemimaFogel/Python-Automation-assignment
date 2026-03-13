"""E2E: load scenario, run search → add to cart → assert total via ShoppingService."""

import pytest
from playwright.sync_api import Page

from src.config.scenario_loader import load_scenarios
from tests.test_bootstrap import create_shopping_service


@pytest.mark.parametrize("scenario_index", [0])
def test_shopping_flow_search_add_to_cart_assert_total(
    page: Page,
    artifact_root_path: str | None,
    scenario_index: int,
) -> None:
    """Run one scenario: search, add to cart, assert cart total."""
    scenarios = load_scenarios()
    if not scenarios:
        pytest.skip("No scenarios loaded")
    if not artifact_root_path:
        pytest.skip("No artifact root (global setup may not have run)")
    if scenario_index >= len(scenarios):
        pytest.skip(f"scenario_index {scenario_index} out of range (have {len(scenarios)} scenarios)")
    scenario = scenarios[scenario_index]
    search = scenario["search"]
    cart = scenario["cart"]
    limit = search.get("limit")
    if limit is None:
        limit = 5
    limit = int(limit)

    service = create_shopping_service(page, artifact_root_path)

    urls = service.search_items_by_name_under_price(search["query"], float(search["maxPrice"]), limit)
    urls_to_add = urls[:limit]
    added_count = service.add_items_to_cart(urls_to_add)
    service.assert_cart_total_not_exceeds(float(cart["budgetPerItem"]), added_count)
