# FinBase – AI-Powered Customer Support Assistant

An AI-powered customer support application that uses Retrieval-Augmented Generation (RAG) to answer customer queries using FinBase policy documents.

## 1. Problem Statement

Customers often need to navigate lengthy financial policy documents to find information about banking products, payments, loans, cards, and compliance. This project aims to simplify that process through an AI assistant that provides relevant, accurate, and document-grounded answers.

## 2. Project Overview

FinBase Customer Support Assistant is a full-stack RAG application built with React and FastAPI. It processes FinBase PDF documents, retrieves relevant information using hybrid search, and uses Google Gemini to generate contextual answers with source references.

## 3. Features

- AI-powered customer support interface.
- PDF document processing and intelligent chunking.
- Semantic and keyword-based hybrid retrieval.
- Context-aware follow-up questions.
- Source-based answers and citations.
- Abstention when sufficient information is unavailable.
- Persistent vector storage using ChromaDB.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| LLM | Google Gemini |
| Embeddings | Sentence Transformers |
| Vector Database | ChromaDB |
| Keyword Retrieval | BM25 |
| PDF Processing | PyMuPDF |
| Testing | Pytest, HTTPX |

## 5. System Architecture

```text
Customer
   |
React Frontend
   |
FastAPI Backend
   |
RAG Pipeline
   |
   +-- Semantic Retrieval (ChromaDB)
   |
   +-- Keyword Retrieval (BM25)
   |
Hybrid Retrieval (RRF)
   |
Context Assembly
   |
Google Gemini
   |
Grounded Answer + Sources
   |
React Frontend
```

## 6. RAG Pipeline Explanation

The RAG pipeline follows these stages:

1. Load and extract text from PDF documents.
2. Clean and preprocess extracted content.
3. Divide documents into meaningful chunks.
4. Generate embeddings and store them in ChromaDB.
5. Convert customer questions into embeddings.
6. Retrieve relevant content using semantic and BM25 search.
7. Combine results using Reciprocal Rank Fusion (RRF).
8. Pass retrieved context to Gemini for answer generation.
9. Return answers with supporting sources or abstain when evidence is insufficient.

## 7. Dataset Description

The knowledge base contains six FinBase policy documents covering:

- Fixed Deposits and Wealth Products
- Payments, UPI and Refunds
- Credit Cards
- Savings Accounts and Banking Operations
- Personal Loans
- KYC, Compliance and Security

**Dataset size:** Approximately 152 pages and 1,068 processed chunks.

## 8. Document Preprocessing

PyMuPDF is used for PDF text extraction. Preprocessing includes whitespace normalization, removal of extraction artifacts, and preservation of useful headings, sections, and document metadata.

*Currency note: Some source PDFs contain unreadable currency symbols. Affected values are interpreted as Indian Rupees (INR) as an implementation assumption.*

## 9. Chunking Strategy

A structure-aware chunking approach is used to preserve meaningful document sections, FAQs, and relevant content boundaries.

| Parameter | Value |
|---|---:|
| Chunk Size | 1,000 characters |
| Chunk Overlap | 200 characters |

Overlap helps retain context between adjacent chunks.

## 10. Embedding Model

Sentence Transformers generates vector embeddings for document chunks and customer queries. The same model is used during indexing and retrieval to maintain vector compatibility.

**Model:** `[sentence-transformers/all-MiniLM-L6-v2]`

## 11. Vector Database

ChromaDB stores document chunk IDs, text, embeddings, and metadata. Its persistent storage allows indexed vectors to be reused across application restarts.

**Collection:** `finbase_policy_chunks`

## 12. Retrieval Strategy

The application combines:

- **Semantic Search:** Finds conceptually relevant content using vector similarity.
- **BM25:** Retrieves content based on keyword relevance.
- **Reciprocal Rank Fusion:** Combines both ranked result sets into a unified retrieval ranking.

This hybrid approach balances semantic understanding with exact keyword matching.

## 13. LLM and Prompt Strategy

Google Gemini generates responses using retrieved policy content and relevant conversation history.

The prompt instructs the model to:
- Answer using the supplied policy context.
- Avoid unsupported assumptions.
- Provide clear and relevant responses.
- Acknowledge insufficient information rather than hallucinating answers.

## 14. API Documentation

The FastAPI backend exposes the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend and indexing status |
| POST | `/api/chat` | Process customer questions using RAG |

Interactive API documentation:

`http://127.0.0.1:8000/docs`

## 15. Installation Instructions

**Prerequisites:** Python, Node.js, npm, Git, and a Google Gemini API key.

Clone the repository:

```bash
git clone https://github.com/consoleLo-g/finbase-customer-support-assistant.git
cd finbase-customer-support-assistant
```

Install backend dependencies:

```bash
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

Install frontend dependencies:

```bash
cd frontend
npm install
```

## 16. Environment Variables

Create a root `.env` file:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHROMA_PERSIST_DIRECTORY=./vector_store
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K=4
```

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Never commit API keys or secrets to GitHub.

## 17. Running the Backend

From the project root:

```bash
uvicorn backend.app.main:app --reload
```

Backend: `http://127.0.0.1:8000`

## 18. Running the Frontend

From the frontend directory:

```bash
npm run dev
```

Frontend: `http://localhost:5173`

## 19. Evaluation Methodology

The application was evaluated through functional tests covering:

- PDF loading and preprocessing.
- Chunking quality.
- Retrieval relevance.
- RAG answer generation.
- Source references and citations.
- Abstention for unsupported questions.
- Follow-up question handling.

## 20. Evaluation Results

| Test Area | Result |
|---|---|
| PDF processing | Tested successfully |
| Chunk generation | Approximately 1,068 chunks |
| RAG question answering | Tested across six policy categories |
| Source references | Tested |
| Follow-up questions | Tested |
| Abstention handling | Tested |

These are functional development tests, not formal accuracy benchmarks.

## 21. Deployment URL

- **Frontend:** Not deployed.
- **Backend:** Not deployed.

The application is currently available for local execution.

## 22. Limitations

- Responses depend on the quality and coverage of available policy documents.
- Unsupported questions may require human assistance.
- Retrieval quality depends on the embedding model and document processing.
- Gemini API availability and quotas can affect response generation.
- Conversation history is currently maintained in memory and is not guaranteed to persist across restarts.

## 23. Future Improvements

- Production deployment and monitoring.
- Persistent conversation storage.
- Retrieval reranking and evaluation metrics.
- Improved table and layout extraction.
- User authentication and session management.
- Multilingual query support.
- Expanded policy document coverage.

## 24. Conclusion

FinBase Customer Support Assistant demonstrates the practical use of Retrieval-Augmented Generation in financial customer support. By combining document processing, hybrid retrieval, vector search, and LLM-based generation, it provides a foundation for accurate and context-aware answers grounded in FinBase policy documents.
