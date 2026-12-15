from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(pages, chunk_size=800, chunk_overlap=120):
    """
    Split extracted PDF pages into smaller chunks.
    Preserve source PDF and page number as metadata.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for page in pages:
        page_chunks = splitter.split_text(page["content"])

        for chunk_number, content in enumerate(page_chunks, start=1):
            chunks.append({
                "content": content,
                "source": page["source"],
                "page": page["page"],
                "chunk": chunk_number
            })

    return chunks
