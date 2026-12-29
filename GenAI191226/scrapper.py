from datetime import datetime, timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md

URL = "https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html#cs"
OUT_PATH = Path("data/tnau_paddy_schemes.md")


def scrape_schemes(url: str = URL, out_path: Path = OUT_PATH) -> Path:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; AcademicRAGBot/1.0)"}
    resp = requests.get(url.split("#")[0], headers=headers, timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "noscript"]):
        tag.decompose()

    main = soup.find("main") or soup.body or soup
    markdown_body = md(str(main), heading_style="ATX", strip=["img"])
    cleaned_lines = [line.strip() for line in markdown_body.splitlines()]
    cleaned_md = "\n".join(line for line in cleaned_lines if line)

    header = (
        f"# TNAU Agritech Portal — Paddy Schemes\n"
        f"- Source: {url}\n"
        f"- Scraped At (UTC): {datetime.now(timezone.utc).isoformat()}\n\n"
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(header + cleaned_md, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    saved = scrape_schemes()
    print(f"Saved cleaned Markdown to {saved}")