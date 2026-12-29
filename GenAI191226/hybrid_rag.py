import json
import math
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv
import networkx as nx
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

load_dotenv()

KG_JSON_PATH = Path("data/schemes_kg.json")
VECTOR_INDEX_PATH = Path("data/vector_index.json")


@dataclass
class HybridResult:
    answer: str
    vector_matches: list[dict]
    kg_triplets: list[str]


def load_graph(path: Path = KG_JSON_PATH) -> nx.MultiDiGraph:
    data = json.loads(path.read_text(encoding="utf-8"))
    G = nx.MultiDiGraph()
    for n in data.get("nodes", []):
        nid = n.get("id")
        if nid:
            G.add_node(nid, type=n.get("type", "Entity"), label=n.get("label", nid))
    for e in data.get("edges", []):
        if e.get("source") and e.get("target"):
            G.add_edge(e["source"], e["target"], relation=e.get("relation", "RELATED_TO"))
    return G


def load_vector_records(path: Path = VECTOR_INDEX_PATH) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def retrieve_vector(question: str, records: list[dict], top_k: int = 4) -> list[dict]:
    if not records:
        return []
    q_vec = OpenAIEmbeddings(model="text-embedding-3-small").embed_query(question)
    scored = sorted(
        records,
        key=lambda r: _cosine_similarity(q_vec, r["embedding"]),
        reverse=True,
    )
    return scored[:top_k]


def retrieve_kg_triplets(
    graph: nx.MultiDiGraph,
    question: str,
    max_hops: int = 2,
    limit: int = 15,
) -> list[str]:
    terms = [t.lower().strip(".,?!'\"") for t in question.split() if len(t) > 2]
    seeds = [
        node_id
        for node_id, attrs in graph.nodes(data=True)
        if any(term in f"{node_id} {attrs.get('label', '')}".lower() for term in terms)
    ]

    triplets: list[str] = []
    seen: set[tuple[str, str, str]] = set()

    for seed in seeds[:5]:
        frontier = {seed}
        for _ in range(max_hops):
            next_frontier = set()
            for u in frontier:
                for _, v, data in graph.out_edges(u, data=True):
                    rel = data.get("relation", "RELATED_TO")
                    key = (u, rel, v)
                    if key not in seen:
                        seen.add(key)
                        u_lbl = graph.nodes[u].get("label", u)
                        v_lbl = graph.nodes[v].get("label", v)
                        triplets.append(f"{u_lbl} -[{rel}]-> {v_lbl}")
                        next_frontier.add(v)
            frontier = next_frontier
            if len(triplets) >= limit:
                break
    return triplets[:limit]


def run_hybrid_rag(
    question: str,
    records: list[dict] | None,
    graph: nx.MultiDiGraph | None,
    use_vector: bool = True,
    use_kg: bool = True,
    top_k: int = 4,
    model_name: str = "gpt-4o-mini",
) -> HybridResult:
    vector_matches = retrieve_vector(question, records or [], top_k=top_k) if use_vector else []
    kg_triplets = retrieve_kg_triplets(graph, question) if (use_kg and graph is not None) else []

    context_blocks = []
    if vector_matches:
        chunks_text = "\n\n---\n\n".join(
            f"[{m.get('metadata', {}).get('scheme_name', 'Scheme Section')}] {m['content']}"
            for m in vector_matches
        )
        context_blocks.append(f"VECTOR RETRIEVAL CHUNKS:\n{chunks_text}")

    if kg_triplets:
        context_blocks.append("KNOWLEDGE GRAPH TRIPLES:\n" + "\n".join(f"- {t}" for t in kg_triplets))

    if not context_blocks:
        context_blocks.append("No retrieval sources are currently enabled.")

    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "Answer questions about Tamil Nadu paddy agricultural schemes using ONLY the provided context. "
            "Include exact subsidy amounts, eligibility conditions, and implementing officials when available. "
            "If the context does not contain the answer, state that clearly."
        )),
        ("human", "Question: {question}\n\n{context}"),
    ])

    llm = ChatOpenAI(model=model_name, temperature=0)
    response = llm.invoke(prompt.invoke({"question": question, "context": "\n\n".join(context_blocks)}))

    return HybridResult(
        answer=response.content,
        vector_matches=vector_matches,
        kg_triplets=kg_triplets,
    )