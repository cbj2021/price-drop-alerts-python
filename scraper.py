import re
import time
import logging
import requests
from typing import Optional
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

SELECTORS = {
    "amazon.com":  "span.a-price > span.a-offscreen",
    "bestbuy.com": "[data-testid='customer-price'] span[aria-hidden='true']",
    "walmart.com": "[itemprop='price']",
}

def _get_selector(url):
    for domain, selector in SELECTORS.items():
        if domain in url:
            return selector
    raise ValueError(f"No price selector configured for: {url}")

def get_current_price(url, retries=3, delay=2.0):
    selector = _get_selector(url)
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, headers=HEADERS, timeout=15)
            response.raise_for_status()
            time.sleep(delay)
            soup  = BeautifulSoup(response.text, "html.parser")
            el    = soup.select_one(selector)
            if not el:
                logger.warning(f"Price element not found on attempt {attempt}")
                continue
            raw   = el.get_text(strip=True)
            clean = re.sub(r"[^\d.]", "", raw)
            if not clean:
                continue
            return float(clean)
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed on attempt {attempt}: {e}")
        except ValueError as e:
            logger.error(f"Parse error: {e}")
            break
    logger.error(f"All {retries} attempts failed for {url}")
    return None
