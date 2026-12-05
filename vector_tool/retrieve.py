"""
Retrieval function for ChromaDB.
Exposed as a LangGraph tool.

Uses a max_distance threshold to filter out irrelevant results,
preventing the agent from building answers on unrelated content.
"""

import os
import chromadb
from chromadb.utils import embedding_functions

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHROMA_DIR = os.path.join(BASE_DIR, "chroma_db")
COLLECTION_NAME = "hr_documents"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Cosine distance threshold: results above this are discarded.
# Lower = stricter. 0.7 is a good balance for this project
# (relevant queries: ~0.3-0.5; irrelevant: ~0.9-1.0).
DEFAULT_MAX_DISTANCE = 0.7

_client = None
_collection = None


def _load_collection():
    """Lazy-load the persistent ChromaDB collection."""
    global _client, _collection
    if _collection is None:
        if not os.path.exists(CHROMA_DIR):
            raise FileNotFoundError(
                f"ChromaDB not found at {CHROMA_DIR}. Run build_db.py first."
            )
        _client = chromadb.PersistentClient(path=CHROMA_DIR)
        embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=EMBEDDING_MODEL
        )
        _collection = _client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=embed_fn,
        )


def retrieve_hr_docs(
    query: str,
    k: int = 3,
    max_distance: float = DEFAULT_MAX_DISTANCE,
) -> dict:
    """
    Search HR documents for passages relevant to the query.

    Args:
        query: natural-language question.
        k: number of top passages to retrieve before filtering.
        max_distance: max cosine distance to accept. Results above this
                      are discarded. Default 0.7.

    Returns:
        dict with:
          - query: the original query
          - results: list of {content, source, chunk_index, distance}
          - count: number of accepted results
          - note: (optional) explanation when no results are accepted
    """
    if not query or not query.strip():
        return {
            "query": query,
            "results": [],
            "count": 0,
            "error": "Empty query.",
        }

    try:
        _load_collection()
        res = _collection.query(
            query_texts=[query],
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )

        documents = res.get("documents", [[]])[0]
        metadatas = res.get("metadatas", [[]])[0]
        distances = res.get("distances", [[]])[0]

        results = []
        rejected = 0
        for doc, meta, dist in zip(documents, metadatas, distances):
            dist = float(dist)
            if dist <= max_distance:
                results.append({
                    "content": doc,
                    "source": meta.get("source", "unknown"),
                    "chunk_index": meta.get("chunk_index", -1),
                    "distance": round(dist, 4),
                })
            else:
                rejected += 1

        out = {
            "query": query,
            "results": results,
            "count": len(results),
            "rejected_by_threshold": rejected,
            "max_distance": max_distance,
        }

        if not results:
            out["note"] = (
                f"No sufficiently relevant documents found "
                f"(all distances > {max_distance}). "
                f"Try rephrasing the question with HR-related terms."
            )

        return out

    except Exception as e:
        return {
            "query": query,
            "results": [],
            "count": 0,
            "error": str(e),
        }


# ---------- CLI test ----------
if __name__ == "__main__":
    import json

    test_queries = [
        "What is the policy for overtime?",              # should match
        "How to retain employees at high risk?",         # should match
        "What are the main attrition risk factors?",     # should match
        "career development opportunities",              # should match
        "weather today",                                 # should be rejected
        "how to cook pasta",                             # should be rejected
    ]

    for q in test_queries:
        print(f"\n🔍 Query: {q}")
        out = retrieve_hr_docs(q, k=3)
        print(json.dumps(out, indent=2, ensure_ascii=False))