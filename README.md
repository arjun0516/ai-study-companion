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
