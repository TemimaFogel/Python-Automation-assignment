"""
Home page locator definitions (Tricentis Demo Web Shop).
Search interaction uses the MAIN page-body search form (label "Search keyword:"), not the header
"Search store" box. Locators are scoped to that form so header search is never matched.
"""

from src.models.types import LocatorRegistry

MAIN_SEARCH_FORM = "//form[.//label[contains(.,'Search keyword')] or .//*[contains(.,'Search keyword:')]]"

home_locators: LocatorRegistry = {
    "search-input": [
        {"strategy": "xpath", "value": f"{MAIN_SEARCH_FORM}//input[@name='q' or @id='q'][1]"},
        {"strategy": "xpath", "value": "//label[contains(.,'Search keyword')]/following::input[(@type='text' or not(@type) or @type='search')][1]"},
        {"strategy": "css", "value": '#main form input[name="q"]'},
        {"strategy": "xpath", "value": f"{MAIN_SEARCH_FORM}//input[@type='text'][1]"},
    ],
    "search-button": [
        {"strategy": "xpath", "value": f"{MAIN_SEARCH_FORM}//input[@type='submit']"},
        {"strategy": "xpath", "value": "//label[contains(.,'Search keyword')]/ancestor::form//input[@type='submit']"},
        {"strategy": "css", "value": '#main form input[type="submit"]'},
        {"strategy": "xpath", "value": "//form[.//label[contains(.,'Search keyword')]]//button[@type='submit']"},
    ],
    "overlay-close": [
        {"strategy": "css", "value": 'button[aria-label="Close"], [aria-label="Close"]'},
        {"strategy": "xpath", "value": '//button[contains(@aria-label,"lose") or contains(@class,"close")]'},
        {"strategy": "css", "value": '.modal__close, [class*="close"]'},
    ],
    "overlay-confirm": [
        {"strategy": "role", "value": "Confirm"},
        {"strategy": "xpath", "value": '//button[contains(text(),"Confirm") or contains(text(),"Update") or contains(text(),"Done")]'},
    ],
}
