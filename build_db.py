"""
build_db.py — Run ONCE (and re-run after every content change).

What it does:
  1. Loads content/data.json
  2. Splits each page into ~500-token overlapping chunks
  3. Embeds each chunk with a free HuggingFace model (all-MiniLM-L6-v2)
  4. Stores everything in a local ChromaDB collection at ./chroma_db/

After running, you'll have a chroma_db/ folder. The chatbot reads from it.
"""

from pathlib import Path
import json
import shutil

import chromadb
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "content" / "data.json"
DB_DIR = ROOT / "chroma_db"
COLLECTION_NAME = "pharmavenir"
EMBED_MODEL = "all-MiniLM-L6-v2"  # 384-dim, fast, free, runs on CPU


def main() -> None:
    if not DATA_FILE.exists():
        raise SystemExit(f"Missing {DATA_FILE}. Run extract_content.py first.")

    pages = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    print(f"Loaded {len(pages)} pages from data.json")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1500,        # ~ 500 tokens
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    docs, metadatas, ids = [], [], []
    for page in pages:
        chunks = splitter.split_text(page["content"])
        for i, chunk in enumerate(chunks):
            docs.append(chunk)
            metadatas.append(
                {"page": page["page"], "url": page["url"], "title": page["title"]}
            )
            ids.append(f"{page['page']}-{i}")
    print(f"Split into {len(docs)} chunks")

    # Wipe existing DB so re-runs start clean
    if DB_DIR.exists():
        shutil.rmtree(DB_DIR)

    client = chromadb.PersistentClient(path=str(DB_DIR))
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBED_MODEL
    )
    collection = client.create_collection(name=COLLECTION_NAME, embedding_function=embed_fn)

    # Add in batches (Chroma is happier this way)
    BATCH = 100
    for start in range(0, len(docs), BATCH):
        end = start + BATCH
        collection.add(documents=docs[start:end], metadatas=metadatas[start:end], ids=ids[start:end])
        print(f"  embedded {min(end, len(docs))}/{len(docs)}")

    print(f"\nDone. ChromaDB stored at {DB_DIR}")


if __name__ == "__main__":
    main()
