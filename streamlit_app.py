import requests
import streamlit as st

API_URL = "http://127.0.0.1:8001"


def call_api(method, path, timeout=30, **options):
    try:
        response = method(API_URL + path, timeout=timeout, **options)
        response.raise_for_status()
        return response.json()
    except requests.ConnectionError:
        st.error("Could not connect to the study API. Check that it is running.")
    except requests.RequestException as error:
        if error.response is None:
            st.error(f"Request failed. {error}")
            return None

        try:
            detail = error.response.json().get("detail")
        except ValueError:
            detail = error.response.text
        st.error(detail or str(error))
    return None


def show_message(role, content, sources=None):
    st.markdown("**You**" if role == "user" else "**Assistant**")
    st.markdown(content)
    if sources:
        with st.expander("Sources"):
            for source in sources:
                st.markdown(f"{source['filename']}, PDF page {source['page']}")


st.set_page_config(page_title="AI Study Companion")
st.title("AI Study Companion")

with st.sidebar:
    st.header("Chats")
    if st.button("New chat"):
        new_chat = call_api(requests.post, "/chats", json={"title": "New Chat"})
        if new_chat:
            st.session_state.chat_id = new_chat["id"]

    chats = call_api(requests.get, "/chats") or []
    chat_titles = {chat["id"]: chat["title"] for chat in chats}
    for item_id, title in chat_titles.items():
        if st.button(title, key=f"chat_{item_id}", width="stretch"):
            st.session_state.chat_id = item_id

chat_id = st.session_state.get("chat_id")
if chat_id not in chat_titles:
    st.info("Create a new chat or select one from the sidebar to get started.")
    st.stop()

chat_path = f"/chats/{chat_id}"
documents_path = f"{chat_path}/documents"
chat_title = chat_titles[chat_id]

with st.sidebar:
    with st.form(f"rename_{chat_id}"):
        new_title = st.text_input("Chat title", value=chat_title, max_chars=200).strip()
        rename = st.form_submit_button("Rename chat")

    if rename:
        if not new_title:
            st.error("Enter a chat title.")
        elif call_api(requests.put, chat_path, json={"title": new_title}):
            st.rerun()

    if st.button("Delete current chat"):
        if call_api(requests.delete, chat_path):
            st.session_state.chat_id = None
            st.rerun()

    st.header("Documents")
    documents = call_api(requests.get, documents_path) or []
    for document in documents:
        st.caption(document["filename"])
        if st.button("Remove PDF", key=f"remove_pdf_{document['id']}"):
            if call_api(requests.delete, f"{documents_path}/{document['id']}"):
                st.rerun()

    pdf = st.file_uploader("Choose a PDF", type="pdf", key=f"pdf_{chat_id}")
    if pdf is not None and st.button("Upload PDF"):
        files = {"file": (pdf.name, pdf.getvalue(), "application/pdf")}
        with st.spinner("Processing PDF..."):
            uploaded = call_api(requests.post, documents_path, files=files, timeout=300)
        if uploaded:
            st.rerun()

st.subheader(chat_title)
messages = call_api(requests.get, f"{chat_path}/messages")
if messages is None:
    st.stop()
if not messages and not documents:
    st.info("Upload a PDF in the sidebar, then ask a question below.")

for message in messages:
    show_message(message["role"], message["content"], message.get("sources"))

question = st.chat_input("Ask a question about your PDFs")
if question:
    show_message("user", question)
    with st.spinner("Searching your PDFs..."):
        result = call_api(
            requests.post, f"{chat_path}/ask", json={"question": question}, timeout=400
        )
    if result:
        show_message("assistant", result["answer"], result["sources"])
