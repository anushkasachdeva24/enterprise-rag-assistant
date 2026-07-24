# Enterprise RAG Assistant (with Conversation Memory)

A document-grounded Retrieval-Augmented Generation (RAG) assistant with a FastAPI backend and a Streamlit chat UI. Upload PDFs, CSVs, Excel, JSON, or DOCX files and ask questions answered strictly from your own documents — with follow-up questions now resolved correctly using conversation context.

> This project is a fork of [shivamrajput130/enterprise-rag-assistant](https://github.com/shivamrajput130/enterprise-rag-assistant), extended with a **multi-turn conversation memory** feature (see below). All credit for the original RAG pipeline, hybrid retrieval, and tabular analytics engine goes to the original author. Licensed under MIT — see [LICENSE](LICENSE).

---

## 🆕 What I Added: Conversation Memory

The original assistant treated every question independently — a follow-up like *"what about the second one?"* had no idea what "the second one" referred to. I added session-aware conversation memory so the assistant can resolve references across turns while still staying strictly grounded in the retrieved documents (no hallucination from chat history):

- Threaded the last 3 user/assistant turns through the retrieval → prompt → LLM pipeline (`src/rag_chain.py`)
- Extended the FastAPI request schema (`api/schema.py`, `api/routes.py`) to accept an optional `history` array, keeping the API backward-compatible
- Updated the Streamlit UI (`app/streamlit_app.py`) to automatically forward recent chat turns with every new question
- Added an explicit prompt rule instructing the LLM to use history **only** for resolving pronouns/references (e.g. "it", "that", "the previous one") — never as a source of facts — to preserve the project's strict document-grounding guarantee

**Example:**
```
User: What is the probation period?
Assistant: 90 days.
User: What about the notice period?     ← previously answered in isolation
Assistant: [now correctly understood as a follow-up in the same topic thread]
```

---

## Features

- 📄 Multi-format ingestion: PDF, CSV, TXT, JSON, XLS/XLSX, DOCX
- 🔍 Hybrid retrieval: dense embeddings (`BAAI/bge-base-en-v1.5`) + BM25 keyword search
- 🎯 Cross-encoder reranking (`cross-encoder/ms-marco-MiniLM-L-6-v2`) for higher precision
- 🧮 Separate tabular analytics engine for structured queries (counts, filters, aggregates) over CSV/Excel data
- 💬 **Multi-turn conversation memory** (this fork's addition)
- ⚡ LLM inference via Groq (`llama-3.1-8b-instant`) for fast, low-latency responses
- 👍 Feedback capture (positive/negative) with optional Supabase-backed analytics dashboard
- 🐳 Dockerized for one-command deployment

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | FastAPI |
| UI | Streamlit |
| LLM | Groq (Llama 3.1 8B Instant) via `langchain-groq` |
| Embeddings | HuggingFace `BAAI/bge-base-en-v1.5` |
| Vector Store | ChromaDB |
| Reranking | Cross-encoder (MS MARCO MiniLM) |
| Keyword Search | BM25 (`rank-bm25`) |
| Orchestration | LangChain |
| Feedback Storage | Supabase (optional) |
| Containerization | Docker |

## Architecture

```
┌─────────────┐      ┌──────────────┐      ┌───────────────┐
│  Streamlit  │ ───► │   FastAPI    │ ───► │  RAG Pipeline  │
│   Chat UI   │ ◄─── │   Backend    │ ◄─── │ (retrieval+LLM)│
└─────────────┘      └──────────────┘      └───────┬────────┘
                                                     │
                                    ┌────────────────┼────────────────┐
                                    ▼                ▼                ▼
                              Hybrid Retriever   Reranker         Groq LLM
                              (Chroma + BM25)   (Cross-encoder)  (Llama 3.1)
```

## Getting Started

### Prerequisites
- Python 3.11 or 3.12
- A free [Groq API key](https://console.groq.com/keys)

### Setup
```bash
git clone https://github.com/anushkasachdeva24/enterprise-rag-assistant.git
cd  enterprise-rag-assistant

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1

pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

Create a `.env` file in the project root:
```
GROQ_API_KEY=your_key_here
```

Add documents to query:
```bash
mkdir -p data/documents   # then drop in PDFs/CSVs/etc.
```

### Run
In two terminals, from the project root:
```bash
uvicorn api.main:app --reload
streamlit run app/streamlit_app.py
```

Open `http://localhost:8501` for the chat UI, or `http://localhost:8000/docs` for the API.

### Docker (alternative)
```bash
docker build -t rag-assistant .
docker run --env-file .env -p 8000:8000 -p 8501:8501 rag-assistant
```

## License

MIT — see [LICENSE](LICENSE). Original work © 2026 Shivam Rajput; conversation memory extension © 2026 Anushka Sachdeva.
