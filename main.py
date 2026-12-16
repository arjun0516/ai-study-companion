import requests

OLLAMA_URL="http://localhost:11434/api/chat"
MODEL="qwen2.5:3b"

def ask_ai(question : str)->str:
    response=requests.post(
        OLLAMA_URL,
        json={
            "model" : MODEL,
            "messages" : [
                {
                    "role" : "system",
                    "content" : (
                        "You are a helpful study companion. "
                        "Explain concepts clearly for a student."
                    ),

                },
                {"role" : "user" , "content" : question},
            ],
            "stream":False,
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["message"]["content"]

if __name__ == "__main__":
    question=input("Ask your study companion a question:")
    answer=ask_ai(question)
    print("\nAI answer :\n")
    print(answer)

