from src.rag.embedding_generator import generate_embeddings
from src.rag.vector_store import get_collection


def retrieve_policy(query, top_k=3):
    """
    Retrieve the most relevant policy chunks for a natural-language query.
    Returns content, source PDF, page number and relevance distance.
    """
    collection = get_collection()

    if collection.count() == 0:
        return []

    query_embedding = generate_embeddings([query])[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved = []

    for i, content in enumerate(results["documents"][0]):
        metadata = results["metadatas"][0][i]

        retrieved.append({
            "content": content,
            "source": metadata["source"],
            "page": metadata["page"],
            "distance": results["distances"][0][i]
        })

    return retrieved


if __name__ == "__main__":
    question = "What is the maximum acceptable delivery time?"

    print("\nQuestion:", question)
    print("\nRetrieved policy information:")

    for result in retrieve_policy(question):
        print("\nSource:", result["source"])
        print("Page:", result["page"])
        print("Content:", result["content"])
        print("Distance:", result["distance"])
