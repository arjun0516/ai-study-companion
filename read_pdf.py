import pymupdf

PDF_PATH="Multi-Core_Computer_Architecture_Study_Notes.pdf"

def extract_text(pdf_path : str)->str:
    text=""

    with pymupdf.open(pdf_path) as pdf:
        for page in pdf:
            text+=page.get_text() + "\n"

    return text

if __name__ == "__main__":
    extracted_text=extract_text(PDF_PATH)
    print("PDF text extracted successfully!")
    print(f"Characters extracted: {len(extracted_text)}")
    print("\nFirst 2000 characters:\n")
    print(extracted_text[:2000])