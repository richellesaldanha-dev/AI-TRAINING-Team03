from pathlib import Path
from pypdf import PdfReader


DOCUMENTS_DIR = Path("knowledge_base/documents")


def load_pdf(file_path):
    """
    Extract text from a PDF file, page by page.
    """

    file_path = Path(file_path)
    reader = PdfReader(str(file_path))

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "source": file_path.name,
                "page": page_number,
                "content": text.strip()
            })

    return pages


def load_all_pdfs():
    """
    Load all PDF documents from the knowledge_base/documents folder.
    """

    all_pages = []

    pdf_files = list(DOCUMENTS_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF documents found in:", DOCUMENTS_DIR)
        return all_pages

    for pdf_file in pdf_files:
        try:
            pages = load_pdf(pdf_file)
            all_pages.extend(pages)
            print(f"Loaded {pdf_file.name}: {len(pages)} pages")

        except Exception as error:
            print(f"Error loading {pdf_file.name}: {error}")

    return all_pages
