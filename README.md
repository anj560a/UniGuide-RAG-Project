# UniGuide – University Knowledge Assistant

UniGuide is a beginner-friendly Retrieval-Augmented Generation (RAG) project. It answers questions from documents stored in a public GitHub repository.

## What this project does

1. Gets documents from a GitHub repository.
2. Reads PDF, TXT, Markdown, CSV and JSON files.
3. Splits long documents into smaller text chunks.
4. Uses Ollama to create embeddings.
5. Stores the embeddings in ChromaDB.
6. Searches for the most relevant chunks when a user asks a question.
7. Sends those chunks to an Ollama language model through LangChain.
8. Displays an answer and the source filenames.

## Syllabus topics covered

| Syllabus topic | Where it is used |
|---|---|
| Python fundamentals, modules and packages | `app.py` and installed packages |
| File handling and exception handling | Reading documents and handling errors |
| Virtual environments | `.venv` setup |
| APIs and JSON | Ollama API communication and JSON documents |
| Git and GitHub | Getting and versioning source documents |
| Project documentation | `README.md` |
| Text preprocessing | Reading and splitting text |
| Word embeddings | Ollama embedding model |
| Chatbot development | Streamlit chat interface |
| LLMs and prompt engineering | System instructions sent to Ollama |
| RAG | Retrieve relevant document chunks before generating answers |
| LangChain | Text splitting, embeddings and model integration |
| Capstone lifecycle | Problem, source collection, development, testing and demo |

The project focuses mainly on Unit I and Unit VI, with related file handling and software development skills from the other units. It does not claim to implement machine learning, deep learning, sentiment analysis or AI agents.

## Requirements

- Windows, macOS or Linux
- Python 3.11 or 3.12 recommended
- Git installed
- Ollama installed and running
- A public GitHub repository with documents

## 1. Download Ollama models

Open PowerShell:

```powershell
ollama pull llama3.2:1b
ollama pull nomic-embed-text
```

The chat model writes answers. The embedding model turns text into vectors for searching.

## 2. Open the project

Extract the ZIP and open the `uniguide_rag_project` folder in VS Code.

## 3. Create a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 4. Install packages

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 5. Prepare your GitHub source repository

Create a public GitHub repository. Add documents such as:

```text
university-information/
├── course_outline.pdf
├── student_faq.txt
├── attendance_policy.pdf
├── examination_rules.md
└── department_contacts.json
```

Push the files to GitHub. The app reads PDF, TXT, Markdown, CSV and JSON files.

Do not put private student records, passwords or confidential information in a public repository.

## 6. Run UniGuide

Make sure Ollama is running. In the VS Code terminal:

```powershell
python -m streamlit run app.py
```

Open the local URL shown by Streamlit, usually:

```text
http://localhost:8501
```

## 7. Connect GitHub

1. Copy the HTTPS URL of your public GitHub repository.
2. Paste it into the GitHub URL field in the sidebar.
3. Enter the branch name, usually `main`.
4. Click **Connect and build knowledge base**.
5. Wait for indexing to finish.
6. Ask questions about the uploaded documents.

When you change documents in GitHub, click the same button again to fetch and index the latest version.

## Project workflow

GitHub documents → Python file reading → text splitting → Ollama embeddings → ChromaDB → similarity search → LangChain + Ollama → answer with source filenames.

## Important notes

- This is a local student project, not a production university service.
- The starter version supports public GitHub repositories only.
- Git must be installed and available in the terminal.
- Scanned PDFs that contain only images are not supported because OCR is not included.
- The project does not automatically know university policies. It can only answer from documents that you connect.
- Verify important information against the original university documents.
