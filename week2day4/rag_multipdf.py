import os
import sys
import json
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


load_dotenv(override=True)

# Put ALL your PDFs in this folder. Every .pdf inside is indexed in one go.
PDF_FOLDER = "pdfs"
FAISS_DB_PATH = "faiss_index"
INDEX_INFO_FILE = os.path.join(FAISS_DB_PATH, "indexed_files.json")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def get_pdf_files():
    """Return {file_name: last_modified_time} for every PDF in the folder."""
    os.makedirs(PDF_FOLDER, exist_ok=True)
    files = {}
    for name in sorted(os.listdir(PDF_FOLDER)):
        if name.lower().endswith(".pdf"):
            path = os.path.join(PDF_FOLDER, name)
            files[name] = os.path.getmtime(path)
    return files


def create_vector_db(pdf_files):
    print(f"Loading {len(pdf_files)} PDF(s)...")

    documents = []
    for name in pdf_files:
        try:
            pages = PyPDFLoader(os.path.join(PDF_FOLDER, name)).load()
            for page in pages:
                page.metadata["source"] = name  # keep just the file name
            documents.extend(pages)
            print(f"  - {name}: {len(pages)} pages")
        except Exception as e:
            print(f"  - Skipped {name}: {e}")

    if not documents:
        print("No readable text found in the PDFs.")
        sys.exit(1)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks = splitter.split_documents(documents)

    print("Creating FAISS vector DB...")
    vector_db = FAISS.from_documents(chunks, embeddings)
    vector_db.save_local(FAISS_DB_PATH)

    # Remember which files are indexed, so we can detect changes next time
    with open(INDEX_INFO_FILE, "w") as f:
        json.dump(pdf_files, f)

    print("FAISS vector DB saved locally.")
    print(f"Total chunks stored: {len(chunks)}")


def load_vector_db():
    pdf_files = get_pdf_files()

    if not pdf_files:
        print(f"No PDFs found. Put your PDF files in the '{PDF_FOLDER}' folder and run again.")
        sys.exit(1)

    # Rebuild if there is no DB yet, or the PDFs added/removed/changed
    indexed = None
    if os.path.exists(INDEX_INFO_FILE):
        with open(INDEX_INFO_FILE) as f:
            indexed = json.load(f)

    if indexed != pdf_files or "--rebuild" in sys.argv:
        create_vector_db(pdf_files)
    else:
        print(f"Loading existing vector DB ({len(pdf_files)} PDFs).")

    return FAISS.load_local(
        FAISS_DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )


def ask_question(question, vector_db):
    docs = vector_db.similarity_search(question, k=4)

    # Label each chunk with its file so the model can tell sources apart
    context = "\n\n".join(
        f"[Source: {doc.metadata['source']}, page {doc.metadata.get('page', 0) + 1}]\n{doc.page_content}"
        for doc in docs
    )

    prompt = ChatPromptTemplate.from_template("""
You are a helpful RAG assistant.

Answer the user's question only using the given context.
If the answer is not available in the context, say:
"I don't know from the provided documents."

Context:
{context}

Question:
{question}

Answer:
""")

    llm = ChatOpenAI(
        model="gpt-4.1-mini",
        temperature=0
    )

    chain = prompt | llm

    response = chain.invoke({
        "context": context,
        "question": question
    })

    sources = sorted({
        f"{doc.metadata['source']} (page {doc.metadata.get('page', 0) + 1})"
        for doc in docs
    })

    return response.content, sources


def main():
    vector_db = load_vector_db()

    print("\nRAG app is ready.")
    print("Ask questions from your PDFs.")
    print("Type 'exit' to stop.")

    while True:
        question = input("\nAsk question: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("Bye!")
            break

        if not question:
            continue

        answer, sources = ask_question(question, vector_db)

        print("\nAnswer:")
        print(answer)
        print("\nSources:", ", ".join(sources))


if __name__ == "__main__":
    main()