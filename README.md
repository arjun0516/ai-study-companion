# AI Study Companion

Upload PDFs, ask questions, and see which sources the app used to answer. You can study across multiple documents in one chat and revisit earlier conversations from the sidebar.

## How it uses AI

The app uses retrieval-augmented generation (RAG). When you ask a question, it searches your uploaded PDFs for relevant passages and sends those passages along with your question to a large language model (LLM). The model uses that context to generate an answer. Expand **Sources** below the answer to see which documents it drew from.

## Tech stack

| Technology | Role |
| --- | --- |
| Streamlit | Provides the chat interface, PDF uploader, and conversation sidebar |
| FastAPI | Handles requests from the interface, including uploads and chat messages |
| MySQL | Stores chats, messages, and document records |
| SQLAlchemy | Connects the Python backend to MySQL |
| RAG and an LLM | Retrieve relevant passages and generate answers grounded in the PDFs |

## Run locally on Windows

With MySQL configured and the project dependencies installed in `.venv`, open two Command Prompt windows in the project folder.

### 1. Start the FastAPI backend

In the first window, run:

```cmd
.venv\Scripts\activate
python -m uvicorn api:app --reload --port 8001
```

Leave this window running. You can check the backend at http://127.0.0.1:8001/health.

### 2. Start the Streamlit interface

In the second window, run:

```cmd
.venv\Scripts\activate
python -m streamlit run YOUR_STREAMLIT_FILE.py
```

Open the **Local URL** printed in the second window to access the chat interface. Keep both windows running while using the app.
