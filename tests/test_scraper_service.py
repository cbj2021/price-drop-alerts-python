from __future__ import annotations

from pathlib import Path

from scraper_service import ScraperService


def test_extract_price_from_itemprop_meta():
    html = '<meta itemprop="price" content="129.99" />'
    price = ScraperService.extract_price_from_html(html)
    assert price == 129.99


def test_extract_price_from_currency_pattern():
    html = "<div>Now only $1,249.50 today!</div>"
    price = ScraperService.extract_price_from_html(html)
    assert price == 1249.50


def test_check_product_detects_price_drop(tmp_path: Path):
    db_path = tmp_path / "prices.sqlite3"
    service = ScraperService(db_path=str(db_path))

    first = service.check_product(
        url="https://example.com/widget",
        title="Widget",
        html="<span>$99.99</span>",
    )
    second = service.check_product(
        url="https://example.com/widget",
        title="Widget",
        html="<span>$79.49</span>",
    )

    assert first.previous_price is None
    assert first.is_price_drop is False
    assert second.previous_price == 99.99
    assert second.current_price == 79.49
    assert second.is_price_drop is True
    assert second.drop_amount == 20.5
