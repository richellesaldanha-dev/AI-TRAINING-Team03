from src.rag.pdf_loader import load_all_pdfs
from src.rag.text_chunker import split_documents
from src.rag.embedding_generator import generate_embeddings
from src.rag.vector_store import store_chunks


def ingest_knowledge_base():
    print("\n1. Loading policy PDFs...")
    pages = load_all_pdfs()

    if not pages:
        print("No PDF pages found. Ingestion stopped.")
        return

    print("\n2. Splitting documents into chunks...")
    chunks = split_documents(pages)
    print("Total chunks:", len(chunks))

    print("\n3. Generating embeddings...")
    texts = [chunk["content"] for chunk in chunks]
    embeddings = generate_embeddings(texts)
    print("Generated embeddings:", len(embeddings))

    print("\n4. Storing vectors in ChromaDB...")
    total = store_chunks(chunks, embeddings)

    print("\nKnowledge base ingestion completed!")
    print("Total stored chunks:", total)


if __name__ == "__main__":
    ingest_knowledge_base()
