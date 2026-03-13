# Automation Assignment

Playwright-based E2E automation framework for a demo commerce site. Implements a shopping flow: search, filter by price, add to cart, assert cart total. Demonstrates Page Object Model (POM), data-driven tests from JSON, smart locators with fallback, and resilient automation (retries, timeouts, per-run reports).

## Prerequisites

- **Python 3.10+**
- **Playwright for Python** — installed via `pip install -r requirements.txt`
- **Allure CLI** — required for automatic Allure report generation and browser open. See [Troubleshooting](#troubleshooting) if it is missing.
- **Browsers** — install after pip:

```bash
python -m playwright install
```

For multi-browser runs (Firefox, WebKit):

```bash
python -m playwright install firefox webkit
```

## Installation

How to install dependencies:

```bash
pip install -r requirements.txt
python -m playwright install
```

From the project root (with venv optional):

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
python -m playwright install
```

Optional env: `BASE_URL`, `REPORT_ROOT`, `MAX_SEARCH_PAGES` (e.g. `BASE_URL=https://demowebshop.tricentis.com`).

## Running the tests

How to run tests:

```bash
python -m pytest tests/test_shopping_flow.py -v
```

Main command (full suite; Allure report generated when CLI is available):

```bash
python -m pytest
```

- Tests run and Allure raw results are written to `reports/<runId>/allure-results/`.
- After the session, the visual Allure report is generated at **`reports/<runId>/playwright/index.html`** and opened in your browser (when Allure CLI is installed).

Alternatives:

- **Run script** (same behavior: tests + report generation + open): `python scripts/run_with_run_id.py`
- **Headed mode** — Windows: `set PLAYWRIGHT_HEADED=1` then run; macOS/Linux: `export PLAYWRIGHT_HEADED=1` then run.
- **Parallel**: `python scripts/run_with_run_id.py -n 2`
- **Other browsers**: `python -m pytest --browser firefox` (install with `python -m playwright install firefox webkit` first).

Run from project root. If imports fail: Windows `set PYTHONPATH=.` ; macOS/Linux `export PYTHONPATH=.`

## Reports

Each run creates a unique folder `reports/<runId>/`. After every test run (including plain `python -m pytest`), the framework runs **`allure generate ... --clean`** so a **full static Allure HTML report** is written into the existing `playwright/` output directory. You can open it **directly from the filesystem** (double‑click `index.html` or drag into a browser). No `allure open` or `allure serve` is required for a complete report once generation succeeds.

**Report location (static bundle):** `reports/<runId>/playwright/index.html`

The generated folder includes everything needed for local viewing, e.g. `index.html`, `app.js`, `styles.css`, `data/`, `widgets/`.

Directory structure:

```
reports/<runId>/
    artifacts/
        screenshots/
        traces/
    report.html              # pytest-html report
    allure-results/          # raw Allure data (*.json)
    playwright/              # static Allure HTML report (generated after session)
        index.html
        app.js
        styles.css
        data/
        widgets/
```

- **pytest-html:** `report.html` — generated every run.
- **Allure report:** Generated automatically after the session with `allure generate <runDir>/allure-results -o <runDir>/playwright --clean`. Open `playwright/index.html` locally; shows test steps, pass/fail, and attachments.
- **Optional browser open:** Set `PLAYWRIGHT_ALLURE_OPEN=1` if you want the hook to launch the default browser after generation (optional; opening the file from Explorer/Finder avoids `file://` quirks in some setups).
- **Artifacts:** Screenshots and trace zips under `artifacts/`.
- Run context: `reports/.run-context.json`.

## Troubleshooting

**Allure report not generated or not opening**

The framework resolves the Allure CLI in this order: **1)** `ALLURE_CLI_PATH` (if set), **2)** `allure` on PATH, **3)** common Windows locations (e.g. Scoop shims, user profile). If pytest is run from an IDE or another process that does not inherit your terminal PATH, automatic generation may skip.

- **Set Allure explicitly (recommended when PATH is wrong):**  
  Set the full path to the Allure executable so report generation works from any launcher:
  ```bash
  set ALLURE_CLI_PATH=C:\Users\<You>\scoop\shims\allure.cmd
  ```
  (Use your actual path; common after `scoop install allure` is `%USERPROFILE%\scoop\shims\allure.cmd`.)
- **Install Allure:**  
  Windows (scoop): `scoop install allure`  
  Windows (manual): [Allure releases](https://github.com/allure-framework/allure2/releases) — unzip and add the `bin` directory to PATH.  
  macOS: `brew install allure`  
  Other: [Allure documentation](https://allurereport.org/docs/).

If no executable is found, the run still succeeds and prints the exact manual command, for example:

```bash
allure generate reports/<runId>/allure-results -o reports/<runId>/playwright --clean
```

Then open `reports/<runId>/playwright/index.html` in your browser.

## Architecture overview

The framework follows the **Page Object Model (POM)** and **OOP**. Flow: **tests** → **service layer** (ShoppingService) → **page objects** → **LocatorResolver** → Playwright. Key layers: tests, services, pages, locators, core. Tests load scenarios from `data/scenarios.json` and call only the service API. **Smart locators:** each UI element has multiple candidates in `src/locators/*_locators.py`; LocatorResolver tries them sequentially and captures a screenshot on final failure. Cart total: subtotal first, then total.

## Data

`data/scenarios.json` shape:

```json
{
  "scenarios": [
    {
      "name": "string",
      "search": { "query": "string", "maxPrice": "number", "limit": 5 },
      "cart": { "budgetPerItem": "number" }
    }
  ]
}
```

The test runs the first scenario by default. See `data/schema.md` for details.

## Limitations and assumptions

**Authentication** — The authentication method exists as an extension point but is a no-op for the demo flow; the demo site does not require login for the tested scenario.

**Demo site** — Tests run against the Tricentis Demo Web Shop (public demo). Occasional instability is possible.

**Browsers** — Default is Chromium. Use `--browser firefox` or `--browser webkit` (install those browsers with Playwright first).

**Scenario scope** — Scenarios are intentionally simplified for the assignment scope.

**Currency** — The demo site uses a single displayed currency; the test validates cart totals against that value.

## Project layout

| Path | Purpose |
|------|--------|
| `src/config` | Config, env, scenario loader |
| `src/core` | BasePage, LocatorResolver, Logger, ArtifactService |
| `src/locators` | Element keys and candidate selectors |
| `src/pages` | HomePage, SearchResultsPage, ProductPage, CartPage |
| `src/services` | ShoppingService |
| `src/utils` | PriceParser, VariantSelector |
| `data` | scenarios.json, schema.md |
| `tests` | global_setup, conftest, test_shopping_flow, test_bootstrap |
| `scripts` | run_with_run_id.py |
