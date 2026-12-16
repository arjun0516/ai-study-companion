# AI Study Companion

Upload PDFs, ask questions, and see which sources the app used to answer. You can study across multiple documents in one chat and revisit earlier conversations from the sidebar.

##Demo

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/c478c1c5-0d7b-499f-96e5-5aff6dc28d7b" />

[Watch the AI Study Companion demo on LinkedIn] : https://lnkd.in/p/gYFD8XpB

## How it uses AI

The app uses retrieval-augmented generation (RAG). When you ask a question, it searches your uploaded PDFs for relevant passages and sends those passages along with your question to a large language model (LLM). The model uses that context to generate an answer. Expand **Sources** below the answer to see which documents it drew from.

## Tech stack

| Technology | Role |
| --- | --- |
| Streamlit | Provides the chat interface, PDF uploader, and conversation sidebar |
| FastAPI | Handles requests from the interface, including uploads and chat messages |
| MySQL | Stores chats, messages, and document records |
| SQLAlchemy | Connects the Python backend to MySQL |
| Qwen2.5 3B via Ollama | Generates answers locally using passages retrieved from the uploaded PDFs |

## Install dependencies on Windows

Open Command Prompt in the project folder. Create a virtual environment, activate it, and install the packages listed in `requirements.txt`:

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Configure MySQL

1. Start MySQL and run this command in MySQL Workbench to create the database:

   ```sql
   CREATE DATABASE IF NOT EXISTS ai_study_companion;
   ```

2. In the project folder, create a file named `.env` next to `database.py`. Add this line:

   ```dotenv
   DB_URL=mysql+pymysql://YOUR_USERNAME:YOUR_PASSWORD@localhost:3306/ai_study_companion
   ```

3. Replace `YOUR_USERNAME` and `YOUR_PASSWORD` with your local MySQL credentials. If your password contains `@`, write it as `%40` in the URL. Keep the `.env` file private.

## Set up the local AI model

Install [Ollama for Windows](https://ollama.com/download/windows) and open it. In Command Prompt, download the model used for chat answers:

```cmd
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

Keep Ollama running while using the app. The backend sends questions and PDF excerpts to `http://localhost:11434/api/chat`.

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
python -m streamlit run streamlit_app.py
```

Open the **Local URL** printed in the second window to access the chat interface. Keep both windows running while using the app.
