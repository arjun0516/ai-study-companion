
def split_into_chunks(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break
        start += chunk_size - overlap

    return chunks


if __name__ == "__main__":

    from read_pdf import extract_text

    PDF_PATH="Multi-Core_Computer_Architecture_Study_Notes.pdf"

    extracted_text=extract_text(PDF_PATH)
    chunk=split_into_chunks(extracted_text)

    print("PDF text extracted successfully!")
    print("Total characters:", len(extracted_text))
    print("Total chunks:", len(chunk))

    if chunk:
        print("First chunk length:", len(chunk[0]))
        print("\nFirst chunk:\n")
        print(chunk[0])
