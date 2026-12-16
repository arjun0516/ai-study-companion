
import json
from pathlib import Path

import requests

from search_pdf import search_pdf
from document_utils import choose_document, DATA_DIR


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"

MIN_SIMILARITY = 0.50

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



def generate_answer(question: str, context: str) -> str:
    system_prompt = (
        "You are a careful AI study companion. "
    "Answer the user's question using only the provided study-note excerpts. "
    "Do not add facts from your general knowledge. "
    "If the excerpts do not contain enough information, "
    "clearly say: 'I don't know based on the provided study notes.' "
    "Do not guess or present unsupported assumptions as facts. "
    "Explain concepts clearly for a student. "
    "When possible, cite the relevant source page using the format "
    "'(PDF page X)', where X is the page number shown in the excerpts."

    )

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": (
                        f"Study-note excerpts:\n{context}\n\n"
                        f"Question: {question}"
                    ),
                },
            ],
            "stream": False,
        },
        timeout=(5, 240),
    )

    response.raise_for_status()

    return response.json()["message"]["content"]


def main():
    document_name = choose_document()

    question = input("Ask your study companion: ")

    print("\nSearching your PDF...")

    results = search_pdf(
        question,
        document_name,
        top_k=3,
    )

    results = [result for result in results if result["score"] >= MIN_SIMILARITY]
    if not results:
        print("\nI don't know based on the provided study notes.")
        return

    context = "\n\n".join(
    f"[PDF page {result['page']}]\n{result['text']}"
    for result in results
    )

    print("\nGenerating answer...")

    answer = generate_answer(question, context)

    print("\n" + "=" * 50)
    print("AI STUDY COMPANION — ANSWER")
    print("=" * 50)

    print(answer)

    cited_pages = sorted({
        result["page"] for result in results
    })

    document_path = DATA_DIR / document_name

    with document_path.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    original_pdf = saved_data.get("filename") or Path(saved_data["pdf_path"]).name

    print("\n" + "-" * 50)
    print("SOURCES")
    print("-" * 50)

    print(f"Document: {original_pdf}")
    print(f"PDF pages: {', '.join(map(str, cited_pages))}")

    print("=" * 50)



if __name__ == "__main__":
    main()
