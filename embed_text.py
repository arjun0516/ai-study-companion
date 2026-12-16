import requests
import math

OLLAMA_URL="http://localhost:11434/api/embed"
model="nomic-embed-text"

def get_embedding(text: str)->list[float]:
    response=requests.post(
        OLLAMA_URL,
        json={
            "model":model,
            "input":text,
        },
        timeout=(5, 120),
    )
    response.raise_for_status()
    data=response.json()

    return data["embeddings"][0]

def cosine_similarity(
        vector_a:list[float],
        vector_b:list[float],
)->float:
    if len(vector_a) != len(vector_b):
        raise ValueError("Embedding dimensions differ. Reprocess the PDF with the current embedding model.")
    dot_product=sum(a * b for a , b in zip(vector_a,vector_b))

    mag_a=math.sqrt(sum(a*a for a in vector_a))
    mag_b=math.sqrt(sum(b*b for b in vector_b))

    if(mag_a==0 or mag_b==0):
        return 0.0

    return dot_product/(mag_a*mag_b)



if __name__ == "__main__":
    sentence_a = "A cache makes memory access faster."
    sentence_b = "Cache memory reduces data access time."
    sentence_c = "The weather is sunny today."

    embedding_a = get_embedding(sentence_a)
    embedding_b = get_embedding(sentence_b)
    embedding_c = get_embedding(sentence_c)

    print(
        "A vs B:",
        round(cosine_similarity(embedding_a, embedding_b), 4),
    )
    print(
        "A vs C:",
        round(cosine_similarity(embedding_a, embedding_c), 4),
    )
