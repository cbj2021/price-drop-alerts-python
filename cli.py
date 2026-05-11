"""CLI entrypoint for the price-drop scraper service."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from scraper_service import PriceCheckResult, ScraperService


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run price checks and store results in the local SQLite database.",
    )
    parser.add_argument(
        "--db-path",
        default="data/prices.db",
        help="Path to SQLite database file (default: data/prices.db).",
    )
    parser.add_argument(
        "--url",
        help="Single product URL to check.",
    )
    parser.add_argument(
        "--title",
        help="Optional title for --url mode.",
    )
    parser.add_argument(
        "--input-file",
        help="JSON file containing products to check. Format: "
        '[{"url":"https://...","title":"Optional"}]',
    )
    parser.add_argument(
        "--output",
        choices=("text", "json"),
        default="text",
        help="Output format for results.",
    )
    return parser


def _load_products(args: argparse.Namespace) -> list[dict[str, str]]:
    if args.url and args.input_file:
        raise ValueError("Use either --url or --input-file, not both.")
    if not args.url and not args.input_file:
        raise ValueError("You must provide --url or --input-file.")

    if args.url:
        product: dict[str, str] = {"url": args.url}
        if args.title:
            product["title"] = args.title
        return [product]

    payload = json.loads(Path(args.input_file).read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("Input JSON must be a list of product objects.")

    products: list[dict[str, str]] = []
    for idx, item in enumerate(payload):
        if not isinstance(item, dict) or "url" not in item:
            raise ValueError(f"Item at index {idx} must be an object with a 'url' field.")
        product = {"url": str(item["url"])}
        if "title" in item and item["title"] is not None:
            product["title"] = str(item["title"])
        products.append(product)
    return products


def _to_dict(result: PriceCheckResult) -> dict[str, Any]:
    return {
        "url": result.url,
        "title": result.title,
        "current_price": result.current_price,
        "previous_price": result.previous_price,
        "is_price_drop": result.is_price_drop,
        "drop_amount": result.drop_amount,
    }


def _print_text(results: list[PriceCheckResult]) -> None:
    for result in results:
        status = "DROP" if result.is_price_drop else "NO_CHANGE"
        previous = "N/A" if result.previous_price is None else f"{result.previous_price:.2f}"
        print(
            f"[{status}] {result.url} | current={result.current_price:.2f} "
            f"previous={previous} drop={result.drop_amount:.2f}"
        )


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()

    try:
        products = _load_products(args)
    except Exception as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2

    service = ScraperService(db_path=args.db_path)
    results: list[PriceCheckResult] = []
    errors: list[str] = []

    for product in products:
        try:
            results.append(
                service.check_product(
                    url=product["url"],
                    title=product.get("title"),
                )
            )
        except Exception as exc:
            errors.append(f"{product['url']}: {exc}")

    if args.output == "json":
        print(json.dumps([_to_dict(result) for result in results], indent=2))
    else:
        _print_text(results)

    if errors:
        for error in errors:
            print(f"Check failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
