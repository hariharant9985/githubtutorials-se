import re
from datetime import datetime
from playwright.sync_api import sync_playwright

URL = "https://groww.in/gold-rates/gold-rate-today-in-hyderabad"

print("Starting the playwright automation...")
print(f"Current date and time: {datetime.now()}")

with sync_playwright() as p:
    # Use headless=False if you want to watch the browser open on screen
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(
        user_agent=(
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        )
    )
    page = context.new_page()

    print("Navigating to the gold price website...")
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)

    print("Waiting for the gold price data to load...")
    # Wait for actual visible text on Groww instead of a '.gold-price' CSS class
    page.get_by_text("24K Gold", exact=False).first.wait_for(state="visible", timeout=30000)

    # Read visible page text and extract the 24K and 22K prices
    body_text = page.inner_text("body")

    match_24k = re.search(r"24K Gold\s*/\s*10gm.*?(₹[\d,]+\.\d+)", body_text, re.DOTALL)
    match_22k = re.search(r"22K Gold\s*/\s*10gm.*?(₹[\d,]+\.\d+)", body_text, re.DOTALL)

    gold_24k = match_24k.group(1) if match_24k else "Not Found"
    gold_22k = match_22k.group(1) if match_22k else "Not Found"

    print(f"24K Gold (10g) in Hyderabad: {gold_24k}")
    print(f"22K Gold (10g) in Hyderabad: {gold_22k}")

    browser.close()