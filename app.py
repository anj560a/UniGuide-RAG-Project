import json
import os
import shutil
import subprocess
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma

load_dotenv()

APP_NAME = "UniGuide - University Knowledge Assistant"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2:1b")
EMBEDDING_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

SOURCE_FOLDER = Path("sources")
DATABASE_FOLDER = Path("data/chroma_db")
SUPPORTED_FILES = [".txt", ".md", ".pdf", ".csv", ".json"]


def get_github_folder(repository_url, branch):
    repository_url = repository_url.strip().rstrip("/")
    if not repository_url.startswith("https://github.com/"):
        raise ValueError("Please enter a public GitHub URL beginning with https://github.com/")

    folder_name = repository_url.split("/")[-1].replace(".git", "")
    SOURCE_FOLDER.mkdir(exist_ok=True)

    if SOURCE_FOLDER.exists():
        shutil.rmtree(SOURCE_FOLDER)
    SOURCE_FOLDER.mkdir(exist_ok=True)

    subprocess.run(
        [
            "git", "clone", "--depth", "1",
            "--single-branch", "--branch", branch,
            repository_url, str(SOURCE_FOLDER / folder_name)
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=180
    )
    return SOURCE_FOLDER / folder_name


def read_documents(folder):
    documents = []
    ignored = {".git", ".venv", "venv", "node_modules", "__pycache__"}

    for file_path in folder.rglob("*"):
        if not file_path.is_file():
            continue
        if any(part in ignored for part in file_path.parts):
            continue
        if file_path.suffix.lower() not in SUPPORTED_FILES:
            continue
        if file_path.stat().st_size > 2_000_000:
            continue

        relative_name = str(file_path.relative_to(folder))

        try:
            if file_path.suffix.lower() == ".pdf":
                pdf = PdfReader(str(file_path))
                for page_number, page in enumerate(pdf.pages, start=1):
                    page_text = page.extract_text() or ""
                    if page_text.strip():
                        documents.append(
                            Document(
                                page_content=page_text,
                                metadata={
                                    "source": relative_name,
                                    "page": page_number
                                }
                            )
                        )
            else:
                text = file_path.read_text(encoding="utf-8", errors="ignore")
                if text.strip():
                    documents.append(
                        Document(
                            page_content=text,
                            metadata={"source": relative_name}
                        )
                    )
        except Exception:
            pass

    return documents


def create_search_database(documents):
    if not documents:
        raise ValueError(
            "No readable documents found. Add PDF, TXT, Markdown, CSV or JSON files to GitHub."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100
    )
    chunks = splitter.split_documents(documents)

    if DATABASE_FOLDER.exists():
        shutil.rmtree(DATABASE_FOLDER)
    DATABASE_FOLDER.mkdir(parents=True, exist_ok=True)

    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_URL
    )

    database = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(DATABASE_FOLDER)
    )
    return database, len(chunks)


def get_answer(question, database):
    relevant_chunks = database.similarity_search(question, k=3)

    if not relevant_chunks:
        return "I could not find an answer in the connected documents.", []

    context = ""
    sources = []

    for item in relevant_chunks:
        source = item.metadata.get("source", "Unknown file")
        page = item.metadata.get("page")
        source_name = f"{source}, page {page}" if page else source
        context += f"\n\nSOURCE: {source_name}\n{item.page_content}"
        if source_name not in sources:
            sources.append(source_name)

    prompt = f"""
You are UniGuide, a university information assistant.

Answer the question using only the information in the context.
If the answer is not present, say that you could not find it in the connected documents.
Do not make up dates, rules, fees, contact details or policies.
Keep the answer simple and clear.

CONTEXT:
{context}

QUESTION:
{question}
"""

    model = ChatOllama(
        model=CHAT_MODEL,
        base_url=OLLAMA_URL,
        temperature=0.2,
        num_predict=220
    )

    response = model.invoke(prompt)
    return response.content, sources


st.set_page_config(page_title=APP_NAME, page_icon="🎓", layout="centered")
st.title("🎓 UniGuide")
st.subheader("University Knowledge Assistant")
st.write(
    "Ask questions about university documents, course information, "
    "rules, notices and student services."
)

with st.sidebar:
    st.header("Connect GitHub")
    repository_url = st.text_input(
        "Public repository URL",
        placeholder="https://github.com/username/repository"
    )
    branch_name = st.text_input("Branch", value="main")

    if st.button("Connect and build knowledge base", width="stretch"):
        try:
            with st.spinner("Getting documents from GitHub..."):
                repository_folder = get_github_folder(repository_url, branch_name)

            with st.spinner("Reading documents and creating search index..."):
                source_documents = read_documents(repository_folder)
                database, chunk_count = create_search_database(source_documents)

            st.session_state.database = database
            st.session_state.repository = repository_url
            st.session_state.file_count = len(source_documents)
            st.session_state.chunk_count = chunk_count
            st.session_state.chat_history = []
            st.success(f"Connected! Read {len(source_documents)} documents and created {chunk_count} text chunks.")

        except subprocess.CalledProcessError as error:
            message = error.stderr or error.stdout or str(error)
            st.error(f"GitHub error: {message[-700:]}")
        except Exception as error:
            st.error(str(error))

if "database" not in st.session_state:
    st.session_state.database = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if st.session_state.database is None:
    st.info(
        "To begin, enter the URL of a public GitHub repository in the sidebar "
        "and select **Connect and build knowledge base**."
    )
    st.markdown(
        "Your repository can contain PDF, TXT, Markdown, CSV and JSON files. "
        "The app reads these files and makes them searchable."
    )
else:
    st.success(
        f"Connected to {st.session_state.repository} | "
        f"{st.session_state.file_count} documents | "
        f"{st.session_state.chunk_count} text chunks"
    )

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
        if message.get("sources"):
            st.caption("Sources: " + " | ".join(message["sources"]))

question = st.chat_input(
    "Ask a question about the connected documents...",
    disabled=st.session_state.database is None
)

if question:
    st.session_state.chat_history.append({"role": "user", "text": question})

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching documents..."):
            try:
                answer, source_list = get_answer(question, st.session_state.database)
            except Exception as error:
                answer, source_list = f"Something went wrong: {error}", []

        st.markdown(answer)
        if source_list:
            st.caption("Sources: " + " | ".join(source_list))

    st.session_state.chat_history.append(
        {"role": "assistant", "text": answer, "sources": source_list}
    )

st.caption("Answers are generated from connected documents. Check the original source for important information.")
