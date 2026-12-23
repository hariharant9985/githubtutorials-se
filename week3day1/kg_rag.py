"""
=============================================================================
 Knowledge Graph RAG for Tamil Nadu Schemes
=============================================================================
"""

import os
import re
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from neo4j import GraphDatabase
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

SCHEME_LIST_URL = os.getenv(
    "SCHEME_LIST_URL",
    "https://www.tn.gov.in/scheme_list.php?dep_id=Mg==",
)

for var_name in ["OPENAI_API_KEY", "NEO4J_URI", "NEO4J_USERNAME", "NEO4J_PASSWORD"]:
    if not os.getenv(var_name):
        raise ValueError(f"Missing {var_name} in .env file. See .env.example")


def fetch_html(url: str, timeout: int = 20) -> str:
    """Fetches HTML from a URL with a browser-like User-Agent and TLS fallback note."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"
    return response.text


def fetch_scheme_detail(detail_url: str) -> str:
    """Optionally fetches extra text from an individual scheme's detail page."""
    try:
        html = fetch_html(detail_url, timeout=15)
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        main = soup.find("main") or soup.body or soup
        text = re.sub(r"\s+", " ", main.get_text(" ", strip=True))
        return text[:2000]
    except Exception as exc:
        return f"Detail page unavailable ({exc})"


def scrape_schemes(url: str, fetch_details: bool = False) -> list[dict]:
    """
    Scrapes schemes from the TN government scheme list page.
    Handles HTML tables first and falls back to scheme-like anchor links.
    """
    html = fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")

    department = "Department (dep_id=Mg==)"
    heading = soup.find(["h1", "h2", "h3"])
    if heading and heading.get_text(strip=True):
        department = re.sub(r"\s+", " ", heading.get_text(strip=True))

    schemes: list[dict] = []
    seen_titles: set[str] = set()

    # Strategy 1: Table rows (common on .gov.in listing pages)
    for row in soup.select("table tr"):
        cols = [re.sub(r"\s+", " ", c.get_text(" ", strip=True)) for c in row.find_all(["td", "th"])]
        if len(cols) < 2 or all(c.lower() in {"sl. no", "s.no", "scheme", "scheme name", "details"} for c in cols):
            continue

        link = row.find("a", href=True)
        detail_url = urljoin(url, link["href"]) if link else url

        title = cols[1] if len(cols) > 1 and cols[0].isdigit() else cols[0]
        summary = " | ".join(cols)
        if not title or title.lower() in seen_titles:
            continue

        seen_titles.add(title.lower())
        details_text = summary
        if fetch_details and detail_url != url:
            details_text = f"{summary}\nFull Details: {fetch_scheme_detail(detail_url)}"

        schemes.append({
            "department": department,
            "name": title,
            "url": detail_url,
            "details": details_text,
        })

    # Strategy 2: Fallback to links if no table rows matched
    if not schemes:
        for a in soup.find_all("a", href=True):
            href = a["href"]
            text = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
            if len(text) < 6:
                continue
            if any(k in href.lower() for k in ["scheme", "view", "detail", "pdf"]):
                full_url = urljoin(url, href)
                key = text.lower()
                if key in seen_titles:
                    continue
                seen_titles.add(key)

                details_text = f"Scheme: {text} | Source: {full_url}"
                if fetch_details and not full_url.lower().endswith(".pdf"):
                    details_text = f"{details_text}\nFull Details: {fetch_scheme_detail(full_url)}"

                schemes.append({
                    "department": department,
                    "name": text,
                    "url": full_url,
                    "details": details_text,
                })

    print(f"Scraped {len(schemes)} schemes from {url}")
    return schemes


def clear_graph(driver):
    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")
    print("Cleared existing graph data.")


def push_schemes_to_graph(driver, schemes: list[dict]):
    with driver.session() as session:
        for scheme in schemes:
            cypher = """
                MERGE (d:Department {name: $department})
                MERGE (s:Scheme {name: $name})
                SET s.url = $url
                CREATE (d)-[:HAS_SCHEME]->(s)
                CREATE (info:SchemeDetails {text: $details, url: $url})
                CREATE (s)-[:HAS_DETAILS]->(info)
            """
            session.run(
                cypher,
                department=scheme["department"],
                name=scheme["name"],
                url=scheme["url"],
                details=scheme["details"],
            )
    print(f"Pushed {len(schemes)} schemes to Neo4j Knowledge Graph!")


def search_graph(driver, user_query: str) -> list[dict]:
    stop_words = {
        "what", "is", "a", "an", "the", "how", "does", "do", "can", "tell",
        "me", "about", "explain", "define", "i", "want", "to", "know", "of",
        "in", "for", "and", "or", "it", "scheme", "schemes", "eligibility",
    }
    words = re.findall(r"\w+", user_query.lower())
    keywords = [w for w in words if w not in stop_words and len(w) > 1] or [
        w for w in words if len(w) > 2
    ]

    results = []
    with driver.session() as session:
        for keyword in keywords:
            cypher = """
                MATCH (d:Department)-[:HAS_SCHEME]->(s:Scheme)-[:HAS_DETAILS]->(info:SchemeDetails)
                WHERE toLower(s.name) CONTAINS toLower($keyword)
                   OR toLower(info.text) CONTAINS toLower($keyword)
                   OR toLower(d.name) CONTAINS toLower($keyword)
                RETURN d.name AS department, s.name AS name, s.url AS url, info.text AS details
                LIMIT 15
            """
            for record in session.run(cypher, keyword=keyword):
                entry = {
                    "department": record["department"],
                    "name": record["name"],
                    "url": record["url"],
                    "details": record["details"],
                }
                if entry not in results:
                    results.append(entry)
    return results


def create_rag_chain():
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        openai_api_key=OPENAI_API_KEY,
    )
    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template="""You are a helpful assistant that answers questions about government schemes
using ONLY the context provided from a Knowledge Graph.

=== Knowledge Graph Context ===
{context}
================================

User Question: {question}

Instructions:
- Answer based ONLY on the context above.
- Include scheme names and source URLs when present.
- If the context is empty or doesn't contain relevant info, say:
  "I don't have information about that in my knowledge graph."
- Keep the answer clear and concise.

Answer:""",
    )
    return prompt | llm


def ask_question(driver, chain, user_question: str) -> str:
    results = search_graph(driver, user_question)
    if results:
        context = "\n\n".join(
            f"Department: {r['department']}\n"
            f"Scheme: {r['name']}\n"
            f"URL: {r['url']}\n"
            f"Details: {r['details']}"
            for r in results
        )
    else:
        context = "(No relevant information found in the Knowledge Graph)"

    print(f"\n  [Graph Search] Found {len(results)} relevant schemes")
    response = chain.invoke({"context": context, "question": user_question})
    return response.content


def main():
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
    driver.verify_connectivity()

    # Set fetch_details=True only if individual scheme pages hold extra eligibility text
    schemes = scrape_schemes(SCHEME_LIST_URL, fetch_details=False)
    if not schemes:
        raise RuntimeError(
            "No schemes parsed. The page may use pagination, JS rendering, or custom markup."
        )

    clear_graph(driver)
    push_schemes_to_graph(driver, schemes)

    chain = create_rag_chain()
    print("Ask me anything about the scraped schemes! Type 'quit' to exit.")

    while True:
        user_input = input("\nYou: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            break
        print(f"\nAssistant: {ask_question(driver, chain, user_input)}")

    driver.close()


if __name__ == "__main__":
    main()