# rag_pdf.py
# ---------------------------------------------------------------
# Simple RAG app over a PDF using LangChain + a local FAISS vector DB.
#
# Flow:  Load PDF -> Split -> Embed -> Store locally (first run only)
#        Then: Ask question -> Retrieve from vector DB -> Answer
#
# SETUP (run once):
#   pip install langchain-community langchain-text-splitters langchain-huggingface \
#               sentence-transformers faiss-cpu pypdf openai python-dotenv
#
# .env file (same folder as this script):
#   OPENAI_API_KEY=sk-...
#
# RUN:
#   python3 rag_pdf.py
#
# To re-build the vector DB (e.g. after changing the PDF):
#   delete the "vector_db" folder and run again.
# ---------------------------------------------------------------

import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv(override=True)

PDF_PATH = "spotify_web_app_architecture.pdf"   # <-- change to your PDF file name
DB_FOLDER = "vector_db"                 # local folder where the vector DB is saved

# Free local embedding model (no API key needed)
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


def build_vector_db():
    """Load the PDF, split it, embed it, and save the vector DB locally."""
    print("Building vector DB from", PDF_PATH, "...")
    documents = PyPDFLoader(PDF_PATH).load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_documents(documents)
    print(f"Split into {len(chunks)} chunks")

    db = FAISS.from_documents(chunks, embeddings)
    db.save_local(DB_FOLDER)
    print("Saved vector DB to ./" + DB_FOLDER)
    return db


def load_vector_db():
    """Load the saved vector DB, or build it if it does not exist yet."""
    if os.path.exists(DB_FOLDER):
        print("Loading existing vector DB from ./" + DB_FOLDER)
        return FAISS.load_local(
            DB_FOLDER, embeddings, allow_dangerous_deserialization=True
        )
    return build_vector_db()


def answer_question(db, question):
    """Retrieve the top chunks from the vector DB and answer with OpenAI."""
    results = db.similarity_search(question, k=4)
    context = "\n\n".join(r.page_content for r in results)

    if not os.getenv("OPENAI_API_KEY"):
        return "(No OPENAI_API_KEY set. Here is the text I retrieved:)\n\n" + context

    from openai import OpenAI

    client = OpenAI()
    prompt = (
        "Answer the question using ONLY the context below. "
        "If the answer is not in the context, say you don't know.\n\n"
        "Context:\n" + context + "\n\nQuestion: " + question
    )
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    db = load_vector_db()
    print("\nAsk questions about your PDF. Type 'exit' to quit.\n")

    while True:
        question = input("You: ").strip()
        if question.lower() in ("exit", "quit", "q"):
            break
        if not question:
            continue
        print("\nAnswer:", answer_question(db, question), "\n")