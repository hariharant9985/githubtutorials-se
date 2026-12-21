import time 
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://www.amazon.com")
    time.sleep(5)  # Wait for the page to load
    page.screenshot(path="amazon.png", full_page=True)

#navigation to weather website
page.goto("https://www.weather.com/en-IN/in/telangana/hyderabad/locality/nampally-mandal/today")
page.screencast(path="weather.png", full_page=True)

#clicking
page.click("text='Full Forecast'")
page.screencast(path="forecast.png", full_page=True)

