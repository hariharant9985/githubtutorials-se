import json
import re
from pathlib import Path
import networkx as nx
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

load_dotenv()

EXTRACTION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", (
        "Extract a knowledge graph from Tamil Nadu paddy scheme text. "
        "Return ONLY valid JSON with keys 'nodes' and 'edges'. "
        "Each node: {{'id': str, 'type': 'Scheme|Subsidy|Eligibility|Officer|Level', 'label': str}}. "
        "Each edge: {{'source': str, 'target': str, 'relation': str}}."
    )),
    ("human", "{text}"),
])


def _extract_json_object(raw: str) -> dict:
    cleaned = raw.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def build_graph_from_markdown(
    md_path: Path,
    cache_path: Path = Path("data/schemes_kg.json"),
    max_sections: int = 25,
) -> nx.MultiDiGraph:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    raw_text = md_path.read_text(encoding="utf-8")

    # Fallback to chunked text if the scraped file lacks '\n## ' headings
    sections = [s.strip() for s in raw_text.split("\n## ") if len(s.strip()) > 80]
    if not sections:
        sections = [
            raw_text[i : i + 3500].strip()
            for i in range(0, len(raw_text), 3500)
            if len(raw_text[i : i + 3500].strip()) > 80
        ]

    graph_data = {"nodes": [], "edges": []}
    parsed_sections = 0

    for idx, sec in enumerate(sections[:max_sections], start=1):
        msg = EXTRACTION_PROMPT.invoke({"text": sec[:4000]})
        res = llm.invoke(msg)
        content = res.content if isinstance(res.content, str) else str(res.content)
        try:
            parsed = _extract_json_object(content)
            graph_data["nodes"].extend(parsed.get("nodes", []))
            graph_data["edges"].extend(parsed.get("edges", []))
            parsed_sections += 1
        except Exception as exc:
            print(f"[warn] Section {idx} failed to parse JSON: {exc}")

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(graph_data, indent=2), encoding="utf-8")
    print(
        f"Wrote {cache_path} ({parsed_sections}/{min(len(sections), max_sections)} sections, "
        f"{len(graph_data['nodes'])} nodes, {len(graph_data['edges'])} edges)"
    )

    G = nx.MultiDiGraph()
    for n in graph_data["nodes"]:
        nid = n.get("id")
        if nid:
            G.add_node(nid, type=n.get("type", "Entity"), label=n.get("label", nid))
    for e in graph_data["edges"]:
        if e.get("source") and e.get("target"):
            G.add_edge(e["source"], e["target"], relation=e.get("relation", "RELATED_TO"))
    return G


if __name__ == "__main__":
    md_file = Path("data/tnau_paddy_schemes.md")
    if not md_file.exists():
        raise FileNotFoundError(f"Missing {md_file}. Run scraper.py first.")
    build_graph_from_markdown(md_file)