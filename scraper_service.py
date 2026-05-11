"""Core scraper service logic for price-drop tracking."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable
from urllib.request import Request, urlopen

import db

PRICE_PATTERNS = (
    re.compile(r'itemprop=["\']price["\'][^>]*content=["\']([\d,]+(?:\.\d{1,2})?)["\']', re.I),
    re.compile(r'[$€£]\s*([\d,]+(?:\.\d{1,2})?)'),
    re.compile(r'([\d,]+\.\d{2})'),
)


@dataclass
class PriceCheckResult:
    url: str
    title: str | None
    current_price: float
    previous_price: float | None
    is_price_drop: bool
    drop_amount: float


class ScraperService:
    """Fetch product pages, extract prices, and persist pricing updates."""

    def __init__(self, db_path: str, fetcher: Callable[[str], str] | None = None):
        self.db_path = db_path
        self.fetcher = fetcher or self._default_fetcher
        db.init_db(db_path)

    def _default_fetcher(self, url: str) -> str:
        request = Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; PriceDropAlertBot/1.0)"},
        )
        with urlopen(request, timeout=15) as response:
            return response.read().decode("utf-8", errors="ignore")

    @staticmethod
    def extract_price_from_html(html: str) -> float:
        """Extract the first plausible price from page HTML."""
        for pattern in PRICE_PATTERNS:
            match = pattern.search(html)
            if match:
                return float(match.group(1).replace(",", ""))
        raise ValueError("No price found in HTML content.")

    def check_product(self, url: str, title: str | None = None, html: str | None = None) -> PriceCheckResult:
        """Check one product URL, persist the new price, and return check results."""
        content = html if html is not None else self.fetcher(url)
        current_price = self.extract_price_from_html(content)

        existing = db.get_product_by_url(self.db_path, url)
        previous_price = float(existing["price"]) if existing and existing["price"] is not None else None

        product = db.upsert_product(
            self.db_path,
            url=url,
            title=title,
            price=current_price,
        )
        db.add_price_history(
            self.db_path,
            product_id=int(product["id"]),
            price=current_price,
        )

        is_drop = previous_price is not None and current_price < previous_price
        drop_amount = (previous_price - current_price) if is_drop and previous_price is not None else 0.0

        return PriceCheckResult(
            url=url,
            title=product.get("title"),
            current_price=current_price,
            previous_price=previous_price,
            is_price_drop=is_drop,
            drop_amount=round(drop_amount, 2),
        )

    def check_many(self, products: list[dict[str, str]]) -> list[PriceCheckResult]:
        """Check many products in sequence."""
        results: list[PriceCheckResult] = []
        for product in products:
            result = self.check_product(url=product["url"], title=product.get("title"))
            results.append(result)
        return results
