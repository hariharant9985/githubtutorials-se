from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

URL = "https://www.cricbuzz.com/live-cricket-scores/151217/aus-vs-nz-1st-test-new-zealand-tour-of-australia-2026-27"

# Cricbuzz featured match cards are always links pointing to '/live-cricket-scores/'
# You can verify this in Chrome DevTools Console with:
# document.querySelector('a[href*="/live-cricket-scores/"]')
MATCH_CARD_SELECTOR = 'a[href*="/live-cricket-scores/"]'

# Set to False first to watch it run; switch to True to verify headless mode
HEADLESS_MODE = False

def fetch_cricbuzz_live_score():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS_MODE)
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
        )
        page = context.new_page()

        print("Opening Cricbuzz...")
        page.goto(URL, wait_until="domcontentloaded", timeout=30000)

        # Scroll down after loading the website so lazy-loaded score elements render in view
        page.mouse.wheel(0, 100)

        try:
            # Wait dynamically for the first match card containing score text (no fixed sleep)
            first_match_card = page.locator(MATCH_CARD_SELECTOR).filter(has_text="/").first
            first_match_card.wait_for(state="visible", timeout=15000)

            # Extract clean lines of text from the top match card
            raw_text = first_match_card.inner_text()
            lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
            score_output = "\n".join(lines)

            if score_output:
                print("\n--- Latest Match Score ---")
                print(score_output)
                print("--------------------------")
            else:
                print("No live match score is currently available.")

            page.screenshot(path="score.png")
            print("saved score.png")

        except PlaywrightTimeoutError:
            # Fallback if no match currently has a slash score (e.g., only upcoming fixtures)
            print("No live match score is currently running on Cricbuzz.")
            page.screenshot(path="score.png")
            print("saved score.png")

        finally:
            browser.close()


if __name__ == "__main__":
    fetch_cricbuzz_live_score()