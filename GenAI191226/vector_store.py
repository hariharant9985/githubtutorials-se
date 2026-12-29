import json
import math
from pathlib import Path
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from dotenv import load_dotenv
load_dotenv()

INDEX_PATH = Path("data/vector_index.json")


def build_or_load_index(md_path: Path = Path("data/tnau_paddy_schemes.md")) -> list[dict]:
    if INDEX_PATH.exists():
        return json.loads(INDEX_PATH.read_text(encoding="utf-8"))

    text = md_path.read_text(encoding="utf-8")
    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "h1"), ("##", "scheme_group"), ("###", "scheme_name")]
    )
    docs = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=180).split_documents(
        header_splitter.split_text(text)
    )

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectors = embeddings.embed_documents([d.page_content for d in docs])

    records = [
        {"content": d.page_content, "metadata": d.metadata, "embedding": vec}
        for d, vec in zip(docs, vectors)
    ]
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    INDEX_PATH.write_text(json.dumps(records), encoding="utf-8")
    return records


def similarity_search(query: str, records: list[dict], k: int = 4) -> list[dict]:
    q_vec = OpenAIEmbeddings(model="text-embedding-3-small").embed_query(query)

    def cosine(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(y * y for y in b))
        return dot / (na * nb) if na and nb else 0.0

    ranked = sorted(records, key=lambda r: cosine(q_vec, r["embedding"]), reverse=True)
    return ranked[:k]


if __name__ == "__main__":
    recs = build_or_load_index()
    print(f"Indexed {len(recs)} chunks -> {INDEX_PATH}")