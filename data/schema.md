# Scenario data schema

Data-driven scenarios are loaded from `data/scenarios.json`.

## Structure

```json
{
  "scenarios": [
    {
      "name": "string",
      "search": {
        "query": "string",
        "maxPrice": "number",
        "limit": "number (optional, default 5)"
      },
      "cart": {
        "budgetPerItem": "number"
      }
    }
  ]
}
```

- **name**: Identifier for the scenario.
- **search.query**: Search term (e.g. "shoes").
- **search.maxPrice**: Maximum price per item to include in results.
- **search.limit**: Max number of product URLs to return (default 5).
- **cart.budgetPerItem**: Used to compute threshold = itemsCount * budgetPerItem; assertion is total ≤ threshold.

ItemsCount is derived at runtime from the number of URLs returned by search.

## Demo / local runs

The default scenario uses **limit: 2** so demo runs finish quickly and favor first-page results. Pagination remains supported; for local stability against public-site protections, keep the limit small and optionally set **MAX_SEARCH_PAGES=1** in the environment to scan only the first result page.
