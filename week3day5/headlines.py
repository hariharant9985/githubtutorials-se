import requests
from bs4 import BeautifulSoup

html = requests.get("https://www.bbc.com/news", timeout=10).text
soup = BeautifulSoup(html, "html.parser")

for i, h in enumerate(soup.find_all(["h2", "h3"]), 1):
    print(f"{i}. {h.get_text(strip=True)}")