import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CHROMA_DIR = BASE_DIR / "chroma_db"
COLLECTION_NAME = "portfolio_knowledge"

_model = SentenceTransformer("all-MiniLM-L6-v2")

_client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

_collection = _client.get_collection(COLLECTION_NAME)


def retrieve_chunks(question: str, top_k: int = 3):
    query_embedding = _model.encode(question).tolist()

    results = _collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    chunks = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append({
            "content": doc,
            "metadata": meta
        })

    return chunks
