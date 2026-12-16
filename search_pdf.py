
import json
from pathlib import Path

from embed_text import get_embedding, cosine_similarity
from document_utils import choose_document, DATA_DIR


DATA_DIR = Path("data/processed")


def search_pdf(
    question: str,
    document_name: str,
    top_k: int = 3,
) -> list[dict]:
    data_path = DATA_DIR / document_name

    if not data_path.exists():
        raise FileNotFoundError(
            f"Processed document not found: {data_path}. "
            "Run process_pdf.py first."
        )

    with data_path.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    chunks = saved_data["chunks"]
    question_embedding = get_embedding(question)

    results = []

    for chunk in chunks:
        score = cosine_similarity(
            question_embedding,
            chunk["embeddings"],
        )

        results.append({
            "score": score,
            "page": chunk["page"],
            "text": chunk["text"],
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    return results[:top_k]


def search_multiple_pdfs(
    question: str,
    document_names: list[str],
    top_k: int = 3,
) -> list[dict]:
    if not document_names:
        return []

    question_embedding = get_embedding(question)
    results = []

    for document_name in document_names:
        data_path = DATA_DIR / document_name

        if not data_path.exists():
            continue

        with data_path.open("r", encoding="utf-8") as file:
            saved_data = json.load(file)

        original_filename = saved_data.get("filename") or Path(
            saved_data["pdf_path"]
        ).name

        for chunk in saved_data.get("chunks", []):
            score = cosine_similarity(
                question_embedding,
                chunk["embeddings"],
            )

            results.append({
                "score": score,
                "page": chunk["page"],
                "text": chunk["text"],
                "filename": original_filename,
                "document_name": document_name,
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    return results[:top_k]


def main():
    document_name = choose_document()

    question = input(
        "\nWhat would you like to search for? "
    )

    results = search_pdf(
        question,
        document_name,
    )

    print("\nMost relevant passages:\n")

    for result in results:
        print(
            f"Page {result['page']} "
            f"| Similarity: {result['score']:.4f}"
        )
        print(result["text"])
        print()


if __name__ == "__main__":
    main()
