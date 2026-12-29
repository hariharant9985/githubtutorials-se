from pathlib import Path
from dotenv import load_dotenv
import streamlit as st
from hybrid_rag import load_graph, load_vector_records, run_hybrid_rag

load_dotenv()

MD_PATH = Path("data/tnau_paddy_schemes.md")
KG_PATH = Path("data/schemes_kg.json")
VEC_PATH = Path("data/vector_index.json")

st.set_page_config(page_title="TN Agri Schemes — Hybrid RAG", page_icon="🌾", layout="wide")
st.title("🌾 Tamil Nadu Paddy Schemes — Hybrid RAG Chatbot")
st.caption("Source: TNAU Agritech Portal (`Schemes.html#cs`)")

with st.sidebar:
    st.header("Retrieval Controls")
    use_vector = st.toggle("Vector RAG Retrieval (JSON Index)", value=True)
    use_kg = st.toggle("Knowledge Graph Enrichment", value=True)
    top_k = st.slider("Top-K Vector Chunks", min_value=1, max_value=8, value=4)
    show_sources = st.toggle("Show Retrieved Sources & KG Triplets", value=True)
    model_name = st.selectbox("OpenAI Chat Model", ["gpt-4o-mini", "gpt-4o"], index=0)

if not MD_PATH.exists():
    st.warning("Run `python3 scraper.py` first to generate `data/tnau_paddy_schemes.md`.")
    st.stop()

if not KG_PATH.exists() or not VEC_PATH.exists():
    st.warning("Run `python3 kg_builder.py` and `python3 vector_store.py` (or `vector_store.py`) first.")
    st.stop()


@st.cache_resource
def load_resources():
    records = load_vector_records(VEC_PATH)
    graph = load_graph(KG_PATH)
    return records, graph


records, graph = load_resources()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("debug") and show_sources:
            with st.expander("Inspection: Vector Chunks & KG Triplets"):
                st.write("**KG Triplets:**", msg["debug"]["kg_triplets"] or ["None"])
                for i, ch in enumerate(msg["debug"]["vector_matches"], 1):
                    st.markdown(f"**Chunk {i}** ({ch.get('metadata', {})}): {ch['content'][:400]}...")

if prompt := st.chat_input("Ask about seed subsidies, SRI demonstrations, eligibility, or officers..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    result = run_hybrid_rag(
        question=prompt,
        records=records,
        graph=graph,
        use_vector=use_vector,
        use_kg=use_kg,
        top_k=top_k,
        model_name=model_name,
    )

    debug_payload = {
        "vector_matches": result.vector_matches,
        "kg_triplets": result.kg_triplets,
    }
    st.session_state.messages.append({
        "role": "assistant",
        "content": result.answer,
        "debug": debug_payload,
    })

    with st.chat_message("assistant"):
        st.markdown(result.answer)
        if show_sources:
            with st.expander("Inspection: Vector Chunks & KG Triplets"):
                st.write("**KG Triplets:**", result.kg_triplets or ["None"])
                for i, ch in enumerate(result.vector_matches, 1):
                    st.markdown(f"**Chunk {i}** ({ch.get('metadata', {})}): {ch['content'][:400]}...")