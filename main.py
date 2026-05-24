import os
import logging
import schedule
import time
from dotenv import load_dotenv
from db import init_db, get_stored_price, update_price
from scraper import get_current_price
from notifier import send_alert

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

INTERVAL = int(os.getenv("CHECK_INTERVAL_MINUTES", "60"))

PRODUCTS = [
    {
        "id":            "sony-wh1000xm5",
        "name":          "Sony WH-1000XM5 Headphones",
        "url":           "https://www.amazon.com/dp/B09XS7JWHH",
        "threshold_pct": 5,
    },
]

def check_prices():
    logger.info(f"--- Checking {len(PRODUCTS)} product(s) ---")
    for product in PRODUCTS:
        pid       = product["id"]
        name      = product["name"]
        url       = product["url"]
        threshold = product["threshold_pct"]
        try:
            current_price = get_current_price(url)
            if current_price is None:
                logger.warning(f"[{pid}] Could not fetch price — skipping")
                continue
            stored_price = get_stored_price(pid)
            if stored_price is None:
                update_price(pid, name, url, current_price)
                logger.info(f"[{pid}] Seeded at ${current_price:.2f}")
                continue
            drop_pct = ((stored_price - current_price) / stored_price) * 100
            logger.info(f"[{pid}] Was ${stored_price:.2f} -> Now ${current_price:.2f} ({drop_pct:+.1f}%)")
            if drop_pct >= threshold:
                logger.info(f"[{pid}] Price drop detected! Sending alert...")
                send_alert(product_name=name, old_price=stored_price, new_price=current_price, url=url)
                update_price(pid, name, url, current_price)
            elif drop_pct < 0:
                update_price(pid, name, url, current_price)
                logger.info(f"[{pid}] Price increased. Updated baseline.")
        except Exception as e:
            logger.error(f"[{pid}] Error: {e}")

def main():
    logger.info("Price-drop alert system starting up...")
    logger.info(f"Tracking {len(PRODUCTS)} product(s)")
    logger.info(f"Checking every {INTERVAL} minutes")
    logger.info("Press Ctrl+C to stop")
    init_db()
    check_prices()
    schedule.every(INTERVAL).minutes.do(check_prices)
    while True:
        schedule.run_pending()
        time.sleep(30)

if __name__ == "__main__":
    main()
