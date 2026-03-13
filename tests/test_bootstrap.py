"""Build ShoppingService with page objects, locator resolver, and artifact service."""

from playwright.sync_api import Page

from src.config import get_config
from src.core.logger import DefaultLogger
from src.core.artifact_service import ArtifactService
from src.core.locator_resolver import LocatorResolver
from src.core.retry_service import RetryService
from src.locators import locator_registry
from src.pages.home_page import HomePage
from src.pages.search_results_page import SearchResultsPage
from src.pages.product_page import ProductPage
from src.pages.cart_page import CartPage
from src.services.shopping_service import ShoppingService
from src.utils.price_parser import PriceParser
from src.utils.variant_selector import VariantSelector


def create_shopping_service(page: Page, artifact_root_path: str) -> ShoppingService:
    config = get_config()
    page.set_default_timeout(config["timeouts"]["actionTimeoutMs"])
    page.set_default_navigation_timeout(config["timeouts"]["navigationTimeoutMs"])

    logger = DefaultLogger()
    artifact_service = ArtifactService(artifact_root_path)
    locator_resolver = LocatorResolver(locator_registry, logger, artifact_service)
    retry_service = RetryService()
    price_parser = PriceParser()
    variant_selector = VariantSelector()

    home_page = HomePage(page, locator_resolver)
    search_results_page = SearchResultsPage(page, locator_resolver, price_parser, config)
    product_page = ProductPage(page, locator_resolver, variant_selector, config)
    cart_page = CartPage(page, locator_resolver, price_parser, config)

    return ShoppingService(
        home_page,
        search_results_page,
        product_page,
        cart_page,
        config,
        logger,
        artifact_service,
        retry_service,
        price_parser,
    )
