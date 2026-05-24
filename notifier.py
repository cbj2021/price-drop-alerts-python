import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

GMAIL_ADDRESS  = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASS = os.getenv("GMAIL_APP_PASSWORD")
ALERT_EMAIL    = os.getenv("ALERT_EMAIL")

def send_alert(product_name, old_price, new_price, url):
    drop_amt = old_price - new_price
    drop_pct = (drop_amt / old_price) * 100
    subject  = f"Price Drop: {product_name} - Save ${drop_amt:.2f}"
    body_text = (
        f"Price drop alert!\n\n"
        f"Product : {product_name}\n"
        f"Was     : ${old_price:.2f}\n"
        f"Now     : ${new_price:.2f}\n"
        f"Saving  : ${drop_amt:.2f} ({drop_pct:.1f}% off)\n\n"
        f"Buy now : {url}"
    )
    body_html = f"""
    <html><body style="font-family:sans-serif;max-width:480px;margin:auto">
      <h2 style="color:#e85d04">Price Drop Alert</h2>
      <table style="width:100%;border-collapse:collapse">
        <tr><td style="padding:8px;color:#666">Product</td>
            <td style="padding:8px;font-weight:bold">{product_name}</td></tr>
        <tr style="background:#f9f9f9">
            <td style="padding:8px;color:#666">Was</td>
            <td style="padding:8px;text-decoration:line-through;color:#999">${old_price:.2f}</td></tr>
        <tr><td style="padding:8px;color:#666">Now</td>
            <td style="padding:8px;font-size:1.4em;font-weight:bold;color:#2d6a4f">${new_price:.2f}</td></tr>
        <tr style="background:#f9f9f9">
            <td style="padding:8px;color:#666">You save</td>
            <td style="padding:8px;color:#e85d04;font-weight:bold">${drop_amt:.2f} ({drop_pct:.1f}% off)</td></tr>
      </table>
      <br>
      <a href="{url}" style="background:#e85d04;color:white;padding:12px 24px;border-radius:6px;text-decoration:none;display:inline-block">Buy Now</a>
    </body></html>
    """
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = GMAIL_ADDRESS
    msg["To"]      = ALERT_EMAIL
    msg.attach(MIMEText(body_text, "plain"))
    msg.attach(MIMEText(body_html, "html"))
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASS)
            server.sendmail(GMAIL_ADDRESS, ALERT_EMAIL, msg.as_string())
        logger.info(f"Alert sent to {ALERT_EMAIL} for {product_name}")
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        raise
