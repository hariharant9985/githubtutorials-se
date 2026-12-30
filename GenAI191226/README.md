# 🌾 Tamil Nadu Paddy Schemes: Hybrid RAG Chatbot

A Streamlit chatbot that answers questions about Tamil Nadu paddy schemes, such as seed subsidies, demonstrations, training, eligibility and implementing officers. It combines **vector retrieval** with a small **knowledge graph**, then asks an OpenAI chat model to answer from that context only.

Source data: [TNAU Agritech Portal, Paddy Schemes](https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html#cs)

![Chatbot answering a question about farmer training](<Buildathon TN Agri Website.png>)

## Features

- Chat interface with history for the current session (each question is answered independently)
- Switch vector retrieval and knowledge graph enrichment on or off
- Choose how many text chunks to retrieve (Top-K, 1 to 8)
- Choose `gpt-4o-mini` or `gpt-4o` for answers
- Inspect the retrieved chunks and graph triplets behind each answer

## How it works

```mermaid
flowchart LR
    A[TNAU web page] -->|scrapper.py| B[Markdown]
    B -->|vector_store.py| C[(vector_index.json)]
    B -->|kg_builder.py| D[(schemes_kg.json)]
    Q[Question] --> E[hybrid_rag.py]
    C --> E
    D --> E
    E --> F[OpenAI chat model]
    F --> G[Answer in app.py]
```

1. **Scrape:** the page is downloaded, cleaned and saved as Markdown.
2. **Index:** the text is split into chunks (900 characters, 180 overlap) and embedded with `text-embedding-3-small`.
3. **Graph:** `gpt-4o-mini` extracts nodes and relationships from the text.
4. **Retrieve:** the app ranks chunks by cosine similarity, and matches question words against graph node names, following links up to two hops.
5. **Answer:** both results go to the chat model, which is told to use only that context.

## Project structure

```
GenAI191226/
├── app.py              # Streamlit user interface
├── hybrid_rag.py       # Retrieval and answer generation
├── scrapper.py         # Downloads the schemes page as Markdown
├── vector_store.py     # Builds the embedding index
├── kg_builder.py       # Builds the knowledge graph
├── requirements.txt
└── data/
    ├── tnau_paddy_schemes.md   # Scraped text
    ├── vector_index.json       # 56 chunks with embeddings
    └── schemes_kg.json         # 6 nodes, 5 edges
```

## Getting started

You need Python 3.10 or newer and an [OpenAI API key](https://platform.openai.com/api-keys). API calls are billed to your account.

```bash
git clone https://github.com/hariharant9985/githubtutorials-se.git
cd githubtutorials-se/GenAI191226

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a file named `.env` in this folder:

```
OPENAI_API_KEY=your-key-here
```

> **Never commit `.env`.** The current `.gitignore` is empty, so add `.env` and `.venv/` to it first.

Run the app from inside `GenAI191226`, because the data paths are relative:

```bash
streamlit run app.py
```

The data files are already included, so you can run the app straight away.

## Rebuilding the data

```bash
python3 scrapper.py              # note the spelling: two p's
rm data/vector_index.json        # otherwise the old index is reused
python3 vector_store.py
python3 kg_builder.py
```

On Windows, use `del data\vector_index.json` instead of `rm`.

## Example questions

- Are there any training programmes for farmers?
- What subsidy is available for paddy seeds?
- Who implements the Seed Village Scheme at block level?

## Comparing retrieval modes

The knowledge graph toggle and vector toggle let you see what each source contributes. In the run below, the same question gets a detailed answer on some attempts and "not mentioned" on another, when the context held only generic subsidy and officer information.

![Answers to the same question under different retrieval settings](<Buildathon TN Agri Website 1.png>)

## Known limitations

- **The knowledge graph does not yet reflect the scheme details.** `kg_builder.py` splits on `## ` headings, but the scraped file has none. The whole file becomes one section and only its first 4,000 characters are processed, which is mostly page navigation. The six nodes in `schemes_kg.json` are generic as a result, so answers depend mainly on vector retrieval.
- **Chunks carry no scheme names.** The only heading in the Markdown is the page title, so every chunk is labelled with that alone.
- **Scraped text is noisy.** Navigation tables from the web page remain in the Markdown.
- **Graph matching is simple.** Any question word longer than two characters, including words like "the" or "for", can match a node.
- **Some messages in `app.py` and `kg_builder.py` say `scraper.py`.** The file is actually `scrapper.py`.
- `chromadb` and `langchain-chroma` are listed in `requirements.txt` but not used.

## Possible improvements

1. Extract only the page's scheme content when scraping, and keep scheme names as headings.
2. Process the whole document in overlapping sections when building the graph.
3. Ignore common words when matching graph nodes.
4. Show the source link with each answer.

## Disclaimer

This is a learning project. Scheme amounts and eligibility rules change, so confirm them with your local Agriculture Department office before acting on an answer.
