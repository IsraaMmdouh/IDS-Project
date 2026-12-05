"""
Build a ChromaDB vector database from HR documents in vector_tool/docs.
Saves the persistent DB to vector_tool/chroma_db.
"""

import os
import glob
import chromadb
from chromadb.utils import embedding_functions

# ---------- Paths ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
CHROMA_DIR = os.path.join(BASE_DIR, "chroma_db")

# ---------- Config ----------
COLLECTION_NAME = "hr_documents"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ---------- Helpers ----------
def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
    """Split text into overlapping chunks by characters (approx)."""
    text = text.strip()
    if not text:
        return []
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + chunk_size, n)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == n:
            break
        start = end - overlap
    return chunks


def load_documents():
    """Load all .txt files from docs directory."""
    files = sorted(glob.glob(os.path.join(DOCS_DIR, "*.txt")))
    if not files:
        raise FileNotFoundError(f"No .txt files found in {DOCS_DIR}")
    docs = []
    for path in files:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        docs.append({"filename": os.path.basename(path), "content": content})
    return docs


def main():
    print("📥 Loading documents...")
    docs = load_documents()
    print(f"   Found {len(docs)} documents")

    # Chunk all documents
    print("✂️  Chunking documents...")
    all_chunks = []
    metadatas = []
    ids = []
    for doc in docs:
        chunks = chunk_text(doc["content"])
        for i, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            metadatas.append({"source": doc["filename"], "chunk_index": i})
            ids.append(f"{doc['filename']}__chunk_{i}")
    print(f"   Created {len(all_chunks)} chunks")

    # Setup embedding function
    print(f"🤖 Loading embedding model: {EMBEDDING_MODEL}")
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL
    )

    # Setup persistent ChromaDB client
    print(f"💾 Initializing ChromaDB at: {CHROMA_DIR}")
    os.makedirs(CHROMA_DIR, exist_ok=True)
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    # Drop existing collection if any
    try:
        client.delete_collection(COLLECTION_NAME)
        print(f"   Deleted existing collection: {COLLECTION_NAME}")
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=embed_fn,
        metadata={"hnsw:space": "cosine"},
    )

    # Add chunks in batches
    print("📤 Adding chunks to ChromaDB...")
    batch_size = 100
    for i in range(0, len(all_chunks), batch_size):
        collection.add(
            documents=all_chunks[i:i + batch_size],
            metadatas=metadatas[i:i + batch_size],
            ids=ids[i:i + batch_size],
        )
        print(f"   Added batch {i // batch_size + 1} ({min(i + batch_size, len(all_chunks))}/{len(all_chunks)})")

    # Summary
    count = collection.count()
    print(f"\n✅ Done! Collection '{COLLECTION_NAME}' now contains {count} chunks")
    print(f"   Persisted at: {CHROMA_DIR}")


if __name__ == "__main__":
    main()