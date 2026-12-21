import markdown
from PIL import Image
from playwright.sync_api import sync_playwright

with open("7_day_vegetarian_meal_plan_home_exercise_routine.md", "r", encoding="utf-8") as f:
  html_text = markdown.markdown(f.read(), extensions=["tables", "fenced_code"])

styled_html = (
    f"<html><body style='font-family: sans-serif; padding:"
    f" 20px;'>{html_text}</body></html>"
)

with sync_playwright() as p:
  browser = p.chromium.launch()
  page = browser.new_page()
  page.set_content(styled_html)
  page.screenshot(path="temp.png", full_page=True)
  browser.close()

with Image.open("temp.png") as img:
  img.save("output.webp", "WEBP", quality=85)
