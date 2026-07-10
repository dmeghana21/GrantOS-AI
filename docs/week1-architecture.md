# Week 1 Architecture

## Flow

- User uploads a PDF through the frontend using `POST /api/documents/upload`.
- The backend saves the file locally and records its metadata.
- `pdf_parser` extracts text page by page using PyMuPDF, with pdfplumber as a fallback.
- `storage.chunk_text` splits extracted text into overlapping chunks containing `organization_id`, `document_id`, `page_number`, `chunk_index`, and `source_filename`.
- `embeddings.EmbeddingService` generates embeddings using `sentence-transformers/all-MiniLM-L6-v2`.
- `faiss_index.FaissIndex` maintains a separate FAISS index for each organization, with a JSON mapping between vectors and chunk IDs.
- Document metadata, chunks, uploaded files, and FAISS indexes are stored locally in `data/`. PostgreSQL, pgvector, and Supabase are planned for production.
- When a user submits a question to `POST /api/knowledge/query`, the backend:
  - embeds the question;
  - searches the organization’s FAISS index;
  - retrieves the most relevant chunks and metadata;
  - sends the retrieved context to `agent.AnswerAgent`;
  - uses a locally running Qwen model through Ollama to generate a grounded answer;
  - falls back to an extractive summary if Ollama is unavailable;
  - returns a standard not-found response when no relevant context exists.

## Components

- **Frontend:** Next.js, TypeScript, Tailwind CSS
- **Backend:** FastAPI, Python
- **Document Processing:** PyMuPDF, pdfplumber
- **Embeddings:** Sentence Transformers (`all-MiniLM-L6-v2`)
- **Vector Search:** FAISS
- **LLM:** Ollama + Qwen
- **Storage:** Local JSON and FAISS for development; PostgreSQL, pgvector, and Supabase planned for production