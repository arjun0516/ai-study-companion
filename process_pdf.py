
import json
import sys
from tempfile import NamedTemporaryFile
from pathlib import Path

import pymupdf

from chunk_text import split_into_chunks
from embed_text import get_embedding


OUTPUT_DIR = Path("data/processed")


class EmptyPDFError(ValueError):
    pass


def process_pdf(pdf_path: str, document_id: int = None, filename: str = None):
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"Could not find the PDF: {pdf_path}"
        )

    if not pdf_path.is_file():
        raise ValueError("The provided path is not a file.")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Please provide a PDF file.")

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    if document_id is not None:
        output_path = OUTPUT_DIR / f"document_{document_id}.json"
    else:
        output_path = OUTPUT_DIR / f"{pdf_path.stem}.json"

    chunks_data = []

    with pymupdf.open(pdf_path) as pdf:
        total_pages = len(pdf)

        print(f"PDF has {total_pages} pages.")
        print("Extracting text and generating embeddings...\n")

        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text().strip()

            if not page_text:
                continue

            page_chunks = split_into_chunks(page_text)

            for chunk in page_chunks:
                embedding = get_embedding(chunk)

                chunks_data.append({
                    "page": page_number,
                    "text": chunk,
                    "embeddings": embedding,
                })

            print(
                f"Processed page {page_number}/{total_pages}"
            )

    if not chunks_data:
        raise EmptyPDFError("The PDF contains no extractable text.")

    saved_data = {
        "filename": filename or pdf_path.name,
        "pdf_path": str(pdf_path.resolve()),
        "total_pages": total_pages,
        "total_chunks": len(chunks_data),
        "chunks": chunks_data,
    }

    with NamedTemporaryFile(dir=OUTPUT_DIR, delete=False, mode="w", encoding="utf-8") as file:
        temporary = Path(file.name)
        try:
            json.dump(saved_data, file, ensure_ascii=False)
            file.close()
            temporary.replace(output_path)
        finally:
            file.close()
            temporary.unlink(missing_ok=True)

    print("\nPDF processing complete!")
    print(f"Total chunks saved: {len(chunks_data)}")
    print(f"Saved data to: {output_path}")

    return str(output_path.resolve())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(
            'Usage: python process_pdf.py "path\\to\\your_file.pdf"'
        )
        sys.exit(1)

    try:
        process_pdf(sys.argv[1])
    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}")
        sys.exit(1)
