# Price Drop Alerts (Python)
A lightweight price tracking service that scrapes product pages, stores prices in SQLite, and detects drops over time.

## Features
- SQLite-backed product and price history storage
- Scraper service with price extraction from common HTML patterns
- Price-drop detection (`previous_price` vs `current_price`)
- CLI entrypoint for one-off or batch checks
- Pytest test suite for database and scraper integration

## Project structure
- `db.py` — database initialization and persistence helpers
- `scraper_service.py` — core scraper/check logic
- `cli.py` — command-line entrypoint
- `tests/` — test suite

## Quick start
1. Create and activate a virtual environment:
   - `python3 -m venv .venv`
   - `source .venv/bin/activate`
2. Install test dependency:
   - `python -m pip install pytest`
3. Run tests:
   - `python -m pytest`

## CLI usage
Run a single product check:
- `python cli.py --url "https://example.com/product/123" --title "Example Product"`

Run multiple checks from JSON:
- `python cli.py --input-file products.json`

Use a custom database path:
- `python cli.py --db-path data/prices.db --url "https://example.com/item"`

Output JSON instead of text:
- `python cli.py --url "https://example.com/item" --output json`

### Batch input format
`products.json` should be a JSON array:
[
  {"url": "https://example.com/product-1", "title": "Product 1"},
  {"url": "https://example.com/product-2"}
]

## Notes
- The scraper uses standard library HTTP requests (`urllib`).
- Price extraction relies on common currency/meta patterns; complex pages may require pattern extension.
