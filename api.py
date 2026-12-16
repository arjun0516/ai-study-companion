
from fastapi import FastAPI, Depends,HTTPException,UploadFile, File
from requests.exceptions import Timeout
from sqlalchemy.orm import Session
from database import engine, SessionLocal
from database_models import Base, Chat , Message,Document
from schemas import ChatCreate,MessageCreate,AskRequest
import os
import shutil
from tempfile import NamedTemporaryFile
from process_pdf import process_pdf, EmptyPDFError
from search_pdf import search_multiple_pdfs
from rag import generate_answer
from pathlib import Path
from document_utils import DATA_DIR

app = FastAPI()

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "App is running"}


@app.post("/chats")
def create_chat(chat_data: ChatCreate,db: Session = Depends(get_db)):
    new_chat = Chat(title=chat_data.title)

    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)

    return new_chat

@app.get("/chats")
def get_chats(db: Session = Depends(get_db)):
    chats = db.query(Chat).all()
    return chats

@app.get("/chats/{chat_id}")
def get_chat(chat_id: int, db: Session = Depends(get_db)):
    chat = db.query(Chat).filter(Chat.id == chat_id).first()

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    return chat

@app.put("/chats/{chat_id}")
def update_chat(
    chat_id: int,
    chat_data: ChatCreate,
    db: Session = Depends(get_db)
):
    chat = db.query(Chat).filter(Chat.id == chat_id).first()

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    chat.title = chat_data.title

    db.commit()
    db.refresh(chat)

    return chat



@app.delete("/chats/{chat_id}")
def delete_chat(chat_id: int, db: Session = Depends(get_db)):
    chat = db.query(Chat).filter(Chat.id == chat_id).first()

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail="Chat not found",
        )

    documents = (
        db.query(Document)
        .filter(Document.chat_id == chat_id)
        .all()
    )

    document_ids = [document.id for document in documents]
    file_paths = {document.file_path for document in documents}

    try:
        db.query(Message).filter(
            Message.chat_id == chat_id
        ).delete(synchronize_session=False)

        db.query(Document).filter(
            Document.chat_id == chat_id
        ).delete(synchronize_session=False)

        db.delete(chat)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not delete chat and its records.",
        )

    clean_document_files(db, document_ids, file_paths)

    return {
        "message": "Chat and its related records deleted successfully",
        "chat_id": chat_id,
    }


@app.post("/chats/{chat_id}/messages")
def create_message(
    chat_id: int,
    message_data: MessageCreate,
    db: Session = Depends(get_db)
):
    chat = db.query(Chat).filter(Chat.id == chat_id).first()

    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")

    new_message = Message(
        content=message_data.content,
        role=message_data.role,
        chat_id=chat_id
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    return new_message

@app.get("/chats/{chat_id}/messages")
def get_messages(
    chat_id: int,
    db: Session = Depends(get_db)
):
    chat = db.query(Chat).filter(Chat.id == chat_id).first()

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    messages = (
        db.query(Message)
        .filter(Message.chat_id == chat_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
        .all()
    )

    return messages

UPLOAD_DIR = "uploaded_pdfs"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def remove_stored_file(path, directory):
    path = Path(path)
    if path.resolve().is_relative_to(Path(directory).resolve()) and path.is_file():
        path.unlink(missing_ok=True)


def clean_document_files(db, document_ids, file_paths):
    referenced = {Path(path).resolve() for (path,) in db.query(Document.file_path)}
    for document_id in document_ids:
        remove_stored_file(DATA_DIR / f"document_{document_id}.json", DATA_DIR)
    for path in file_paths:
        if Path(path).resolve() not in referenced:
            remove_stored_file(path, UPLOAD_DIR)


@app.post("/chats/{chat_id}/documents")
def upload_pdf(
    chat_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    chat = db.query(Chat).filter(Chat.id == chat_id).first()

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    filename = Path(file.filename or "").name
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    pdf_path = index_path = None
    try:
        with NamedTemporaryFile(dir=UPLOAD_DIR, suffix=".pdf", delete=False) as buffer:
            pdf_path = buffer.name
            shutil.copyfileobj(file.file, buffer)
        document = Document(filename=filename, file_path=pdf_path, chat_id=chat_id)
        db.add(document)
        db.flush()
        index_path = process_pdf(pdf_path, document.id, filename)
        result = {column.name: getattr(document, column.name) for column in Document.__table__.columns}
        db.commit()
        return result
    except Exception as error:
        db.rollback()
        if index_path:
            remove_stored_file(index_path, DATA_DIR)
        if pdf_path:
            remove_stored_file(pdf_path, UPLOAD_DIR)
        if isinstance(error, EmptyPDFError):
            raise HTTPException(422, str(error)) from error
        raise HTTPException(500, "Could not process or save the uploaded PDF.") from error

@app.get("/chats/{chat_id}/documents")
def get_documents(
    chat_id: int,
    db: Session = Depends(get_db)
):
    chat = db.query(Chat).filter(Chat.id == chat_id).first()

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    documents = (
        db.query(Document)
        .filter(Document.chat_id == chat_id)
        .order_by(Document.created_at.asc(), Document.id.asc())
        .all()
    )

    return documents

@app.delete("/chats/{chat_id}/documents/{document_id}")
def delete_document(
    chat_id: int,
    document_id: int,
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.chat_id == chat_id
        )
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found in this chat"
        )

    file_path = document.file_path
    db.delete(document)
    db.commit()
    clean_document_files(db, [document_id], [file_path])

    return {"message": "Document deleted successfully"}



from pathlib import Path
from document_utils import DATA_DIR

MIN_SIMILARITY = 0.50


@app.post("/chats/{chat_id}/ask")
def ask_question(
    chat_id: int,
    request: AskRequest,
    db: Session = Depends(get_db)
):
    chat = db.query(Chat).filter(Chat.id == chat_id).first()

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    documents = (
        db.query(Document)
        .filter(Document.chat_id == chat_id)
        .order_by(Document.id.asc())
        .all()
    )

    if not documents:
        raise HTTPException(
            status_code=400,
            detail="This chat has no uploaded PDFs."
        )

    document_names = [
        f"document_{document.id}.json"
        for document in documents
        if (DATA_DIR / f"document_{document.id}.json").exists()
    ]

    if not document_names:
        raise HTTPException(
            status_code=400,
            detail="No processed PDFs found for this chat."
        )

    retry_hint = "Retry your question without uploading the PDF again."
    try:
        results = search_multiple_pdfs(request.question, document_names, top_k=3)
    except Timeout as error:
        raise HTTPException(504, f"Ollama timed out embedding the question. {retry_hint}") from error

    results = [result for result in results if result["score"] >= MIN_SIMILARITY]
    if not results:
        answer = (
            "I don't know based on the provided study notes."
        )
        sources = []
    else:
        context = "\n\n".join(
            f"[Source: {result['filename']}, "
            f"PDF page {result['page']}]\n"
            f"{result['text']}"
            for result in results
        )

        try:
            answer = generate_answer(request.question, context)
        except Timeout as error:
            raise HTTPException(504, f"Ollama timed out generating the answer. {retry_hint}") from error

        sources = []
        seen_sources = set()

        for result in results:
            source_key = (
                result["filename"],
                result["page"]
            )

            if source_key not in seen_sources:
                seen_sources.add(source_key)
                sources.append({
                    "filename": result["filename"],
                    "page": result["page"],
                    "similarity": round(result["score"], 4)
                })

    user_message = Message(
        content=request.question,
        role="user",
        chat_id=chat_id
    )

    db.add(user_message)

    assistant_message = Message(
        content=answer,
        sources=sources,
        role="assistant",
        chat_id=chat_id
    )

    db.add(assistant_message)
    db.commit()

    return {
        "chat_id": chat_id,
        "question": request.question,
        "answer": answer,
        "sources": sources
    }
