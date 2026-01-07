from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

# ===== PATH SETUP =====
BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge"
CHROMA_DIR = BASE_DIR / "chroma_db"

COLLECTION_NAME = "portfolio_knowledge"


def load_markdown_files():
    documents = []

    for md_file in KNOWLEDGE_DIR.rglob("*.md"):
        with open(md_file, "r", encoding="utf-8") as f:
            content = f.read()

        documents.append({
            "id": md_file.stem,
            "content": content,
            "metadata": {
                "source": str(md_file),
                "project": md_file.stem
            }
        })

    return documents


def build_index():
    print("🔹 Loading knowledge files...")
    documents = load_markdown_files()

    if not documents:
        raise RuntimeError("No markdown files found in knowledge/")

    print(f"🔹 Found {len(documents)} knowledge file(s)")

    # 🔴 CHỐT: PersistentClient
    client = chromadb.PersistentClient(
        path=str(CHROMA_DIR)
    )

    # Reset collection cho dev (an toàn)
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("🔹 Building embeddings and indexing...")

    for doc in documents:
        embedding = model.encode(doc["content"]).tolist()

        collection.add(
            ids=[doc["id"]],
            documents=[doc["content"]],
            metadatas=[doc["metadata"]],
            embeddings=[embedding],
        )

    print("✅ Vector index built and persisted successfully.")


if __name__ == "__main__":
    build_index()
