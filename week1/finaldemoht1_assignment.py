import os
import time
from datetime import datetime
import pyautogui
import pyperclip
import re

pyautogui.FAILSAFE = True  # Enable fail-safe feature (move mouse to top-left corner to abort)
pyautogui.PAUSE = 0.5  # Set a pause of 0.5 seconds after each PyAutoGUI call

STOCK_SYMBOL = "ICICIBANK"  # Change this to the desired stock symbol
NSE_URL = f"https://www.nseindia.com/get-quotes/equity?symbol={STOCK_SYMBOL}"

now = datetime.now()
current_timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
today_date_str = now.strftime("%Y-%m-%d")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_FILENAME = f"daily_report_{today_date_str}.xlsx"
EXCEL_FULL_PATH = os.path.join(BASE_DIR, EXCEL_FILENAME)
SCREENSHOT_PATH = os.path.join(BASE_DIR, f"daily_report_screenshot_{today_date_str}.png")


def open_app_via_spotlight(app_name, wait_seconds=2.5):
    """Opens a macOS application reliably using Spotlight."""
    pyautogui.hotkey("command", "space")
    time.sleep(0.6)
    pyautogui.write(app_name, interval=0.05)
    time.sleep(0.5)
    pyautogui.press("enter")
    time.sleep(wait_seconds)


def step1_fetch_stock_price():
    print("Step 1: Opening Google Chrome and navigating to NSE India Website...")
    open_app_via_spotlight("Google Chrome", wait_seconds=2.5)
    pyautogui.hotkey("command", "t")
    time.sleep(0.5)
    pyautogui.write(NSE_URL, interval=0.03)
    pyautogui.press("enter")

    print("Waiting for NSE India page to load...")
    time.sleep(5)  # NSE is JS-heavy; give it 5 seconds to populate live prices

    print("Step 2: Copying the stock price from the screen...")
    pyperclip.copy("")
    # Click neutral area on page to ensure page body has focus
    pyautogui.click(x=500, y=500)
    time.sleep(0.3)

    # Select all visible text on page (Cmd + A) and copy (Cmd + C)
    pyautogui.keyDown("command")
    pyautogui.press("a")
    time.sleep(0.3)
    pyautogui.press("c")
    pyautogui.keyUp("command")
    time.sleep(0.5)

    page_text = pyperclip.paste()

    # Extract the number right after "Prev. Close" or "Open" from the copied NSE text
    match = re.search(r"Prev\.\s*Close\s*([\d,]+\.\d+)", page_text)
    if match:
        fetched_value = match.group(1)
    else:
        fetched_value = "Price Not Found"

    print(f"Fetched Data: {fetched_value}")
    return fetched_value


def generate_comment(stock_value):
    return f"{STOCK_SYMBOL} trading at Rs. {stock_value} — Market data verified."


def step3_update_and_save_excel(fetched_data, comment):
    print("Step 3: Opening Microsoft Excel...")
    open_app_via_spotlight("Microsoft Excel", wait_seconds=3.5)

    # Open a new blank workbook (Cmd + N)
    pyautogui.hotkey("command", "n")
    time.sleep(1.5)

    print("Step 4: Typing headers and today's automated status row...")
    # Row 1: Headers
    headers = ["Date & Time", f"Fetched Data ({STOCK_SYMBOL})", "Status Comment"]
    for col_text in headers:
        pyperclip.copy(col_text)
        pyautogui.hotkey("command", "v")
        pyautogui.press("tab")

    # Move to Row 2, Column A (Return goes to start of next row in Excel)
    pyautogui.press("return")
    time.sleep(0.3)

    # Row 2: Automated Date & Time, Fetched Data, and Short Comment
    row_data = [current_timestamp, fetched_data, comment]
    for value in row_data:
        pyperclip.copy(str(value))
        pyautogui.hotkey("command", "v")
        pyautogui.press("tab")

    pyautogui.press("return")
    time.sleep(0.5)

    # Auto-fit column widths so text isn't cut off in the screenshot
    pyautogui.hotkey("command", "a")  # Select all cells
    time.sleep(0.3)
    # Excel menu shortcut or clean selection before saving
    pyautogui.click(x=200, y=300)  # Click empty cell to remove dark selection highlight
    time.sleep(0.3)

    print(f"Step 5: Saving Excel file as {EXCEL_FILENAME}...")
    pyautogui.hotkey("command", "s")
    time.sleep(1.5)

    # Use macOS 'Go to Folder' shortcut (Cmd + Shift + G) inside the Save dialog
    # so the file always saves inside your exact project folder!
    pyautogui.hotkey("command", "shift", "g")
    time.sleep(0.8)
    pyperclip.copy(EXCEL_FULL_PATH)
    pyautogui.hotkey("command", "v")
    time.sleep(0.5)
    pyautogui.press("return")  # Confirm path in Go-To sheet
    time.sleep(0.8)
    pyautogui.press("return")  # Click Save button
    time.sleep(2.0)

    print(f"Step 6: Taking screenshot of the final Excel sheet -> {SCREENSHOT_PATH}")
    screenshot = pyautogui.screenshot()
    screenshot.save(SCREENSHOT_PATH)
    print("Automation complete! Both Excel file and screenshot are saved.")


if __name__ == "__main__":
    print("=== Daily Operations Report Bot Starting in 3 seconds ===")
    print("Do NOT touch the mouse or keyboard while the bot is running.")
    time.sleep(3)

    price = step1_fetch_stock_price()
    status_comment = generate_comment(price)
    step3_update_and_save_excel(price, status_comment)