"""Shared types for config, locators, pages, and services."""

from typing import Any, Literal, TypedDict

# Locator types

LocatorStrategy = Literal["xpath", "css", "role"]


class LocatorCandidate(TypedDict):
    strategy: str  # LocatorStrategy
    value: str


ElementKey = str
LocatorRegistry = dict[ElementKey, list[LocatorCandidate]]

# Config


class Timeouts(TypedDict):
    actionTimeoutMs: int
    navigationTimeoutMs: int


class AppConfig(TypedDict, total=False):
    baseUrl: str
    timeouts: Timeouts
    maxSearchPages: int


# Scenarios


class SearchInput(TypedDict, total=False):
    query: str
    maxPrice: float
    limit: int


class CartAssertionInput(TypedDict):
    budgetPerItem: float


class Scenario(TypedDict):
    name: str
    search: SearchInput
    cart: CartAssertionInput


class ScenariosFile(TypedDict):
    scenarios: list[Scenario]


# Retry


class RetryOptions(TypedDict, total=False):
    maxAttempts: int
    delayMs: int
    backoffMultiplier: float
