# QuickDrop Knowledge Base

This folder contains the business policies and operational guidelines used by the DeliveryIQ RAG system.

## Policy Documents

- Business Overview
- Delivery SLA Policy
- Cancellation Policy
- Merchant Performance Guidelines
- Courier Operations Guidelines

## RAG Workflow

1. Policy documents are maintained in Markdown format.
2. Documents are converted into PDF files.
3. PDF text is extracted page by page.
4. Extracted text is split into overlapping chunks.
5. Sentence Transformers generates embeddings using all-MiniLM-L6-v2.
6. ChromaDB stores embeddings and document metadata.
7. The retriever returns relevant policy chunks with source and page information.

## Run the Pipeline

Generate PDFs:

    python -m src.rag.pdf_generator

Ingest documents into ChromaDB:

    python -m src.rag.ingest

Test policy retrieval:

    python -m src.rag.retriever
