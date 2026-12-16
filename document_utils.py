
from pathlib import Path


DATA_DIR = Path("data/processed")


def choose_document() -> str:
    documents = sorted(DATA_DIR.glob("*.json"))

    if not documents:
        raise FileNotFoundError(
            "No processed documents found. "
            "Run process_pdf.py first."
        )

    print("\nAvailable documents:\n")

    for number, document in enumerate(documents, start=1):
        print(f"{number}. {document.stem}")

    while True:
        choice = input("\nChoose a document number: ").strip()

        if choice.isdigit():
            number = int(choice)

            if 1 <= number <= len(documents):
                return documents[number - 1].name

        print("Invalid choice. Please enter a number from the list.")
