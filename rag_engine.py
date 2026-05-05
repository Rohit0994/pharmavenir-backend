"""
rag_engine.py — The brain.

Given a user question:
  1. Embed it and search ChromaDB for the top-K most relevant chunks
  2. Build a prompt that includes those chunks as context
  3. Send to Gemini 1.5 Flash and return the answer (+ source URLs)
"""

from pathlib import Path
import os
from dotenv import load_dotenv

import chromadb
from chromadb.utils import embedding_functions
import google.generativeai as genai

ROOT = Path(__file__).parent
DB_DIR = ROOT / "chroma_db"
COLLECTION_NAME = "pharmavenir"
EMBED_MODEL = "all-MiniLM-L6-v2"
GEMINI_MODEL = "gemini-flash-latest"
TOP_K = 4

load_dotenv(ROOT / ".env")
_API_KEY = os.getenv("GEMINI_API_KEY")
if not _API_KEY or _API_KEY.startswith("PASTE_"):
    raise SystemExit("GEMINI_API_KEY missing in .env. Paste your key first.")
genai.configure(api_key=_API_KEY)

_client = chromadb.PersistentClient(path=str(DB_DIR))
_embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL)
_collection = _client.get_collection(name=COLLECTION_NAME, embedding_function=_embed_fn)
_model = genai.GenerativeModel(GEMINI_MODEL)


SYSTEM_PROMPT = """You are PharmAvenir's friendly virtual assistant.
Answer the user's question using ONLY the context provided below.
If the context does not contain the answer, say so politely and suggest contacting support@pharmavenir.com.
Keep answers concise (2-5 sentences). Use plain language. Never invent products, prices, or medical advice.

Context:
{context}

Question: {question}

Answer:"""


def ask(question: str) -> dict:
    """Return {answer, sources: [{title, url}]}."""
    results = _collection.query(query_texts=[question], n_results=TOP_K)
    docs = results["documents"][0]
    metas = results["metadatas"][0]

    context = "\n\n---\n\n".join(docs)
    prompt = SYSTEM_PROMPT.format(context=context, question=question)
    response = _model.generate_content(prompt)

    # Deduplicate sources
    seen, sources = set(), []
    for m in metas:
        key = m.get("url")
        if key and key not in seen:
            seen.add(key)
            sources.append({"title": m.get("title", ""), "url": key})

    return {"answer": response.text.strip(), "sources": sources}


if __name__ == "__main__":
    # Quick CLI test
    while True:
        q = input("\nAsk: ").strip()
        if not q:
            break
        result = ask(q)
        print("\n" + result["answer"])
        print("\nSources:")
        for s in result["sources"]:
            print(f"  - {s['title']}  ({s['url']})")
