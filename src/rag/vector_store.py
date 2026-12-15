from pathlib import Path
import chromadb

VECTOR_DB_DIR = Path("knowledge_base/vector_store/chroma_db")
COLLECTION_NAME = "quickdrop_policies"


def get_collection():
    """Connect to the persistent ChromaDB collection."""
    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(path=str(VECTOR_DB_DIR))

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
        embedding_function=None
    )

    return collection


def store_chunks(chunks, embeddings):
    """Store text chunks, metadata and embeddings in ChromaDB."""
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings must have the same length.")

    if not chunks:
        return 0

    collection = get_collection()

    ids = [
        f"{chunk['source']}_page{chunk['page']}_chunk{chunk['chunk']}"
        for chunk in chunks
    ]

    collection.upsert(
        ids=ids,
        documents=[chunk["content"] for chunk in chunks],
        metadatas=[
            {
                "source": chunk["source"],
                "page": chunk["page"],
                "chunk": chunk["chunk"]
            }
            for chunk in chunks
        ],
        embeddings=embeddings
    )

    return collection.count()
