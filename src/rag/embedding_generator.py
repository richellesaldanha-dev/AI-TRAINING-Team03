from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"

_model = None


def get_embedding_model():
    """Load the embedding model once and reuse it."""
    global _model

    if _model is None:
        print(f"Loading embedding model: {MODEL_NAME}")
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def generate_embeddings(texts):
    """Convert a list of text strings into embedding vectors."""
    if not texts:
        return []

    model = get_embedding_model()
    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings.tolist()


if __name__ == "__main__":
    sample_texts = [
        "QuickDrop delivery SLA target is 40 minutes.",
        "The cancellation rate is calculated using cancelled orders."
    ]

    vectors = generate_embeddings(sample_texts)

    print("Number of embeddings:", len(vectors))
    print("Embedding dimensions:", len(vectors[0]))
