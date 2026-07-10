from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from uuid import uuid4
import os

from .config import settings
from .schemas import DocumentMeta, UploadResponse, QueryRequest, QueryResponse
from .pdf_parser import parse_pdf_to_pages
from .embeddings import EmbeddingService
from .faiss_index import FaissIndex
from .storage import LocalRepository

app = FastAPI(title="GrantOS AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

repo = LocalRepository(base_path=settings.DATA_DIR)
embedder = EmbeddingService(model_name=settings.EMBEDDING_MODEL)
faiss_mgr = FaissIndex(base_path=settings.DATA_DIR, embedding_dim=embedder.dim)


def serialize_document(doc):
    if hasattr(doc, "dict"):
        return doc.dict()

    return {
        "id": getattr(doc, "id", None),
        "organization_id": getattr(doc, "organization_id", None),
        "filename": getattr(doc, "filename", None),
        "path": getattr(doc, "path", None),
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/documents/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    organization_id: str = Form(...),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    # Check for duplicate document with same filename
    existing_doc = repo.find_document_by_filename(organization_id, file.filename)
    if existing_doc:
        # Delete the existing document (metadata, file, and chunks)
        repo.delete_document(existing_doc.get("id"))
        # Rebuild FAISS index without the deleted chunks
        remaining_chunks = repo.get_all_chunks(organization_id)
        if remaining_chunks:
            faiss_mgr.rebuild_index(organization_id, remaining_chunks)

    org_dir = os.path.join(settings.DATA_DIR, organization_id)
    os.makedirs(org_dir, exist_ok=True)

    doc_id = str(uuid4())
    save_path = os.path.join(org_dir, f"{doc_id}_{file.filename}")

    with open(save_path, "wb") as f:
        f.write(await file.read())

    doc_meta = DocumentMeta(
        id=doc_id,
        organization_id=organization_id,
        filename=file.filename,
        path=save_path,
    )
    repo.save_document(doc_meta)

    pages = parse_pdf_to_pages(save_path)

    chunks = []
    for page_num, page_text in enumerate(pages, start=1):
        page_chunks = repo.chunk_text(
            text=page_text,
            organization_id=organization_id,
            document_id=doc_id,
            page_number=page_num,
            source_filename=file.filename,
        )
        chunks.extend(page_chunks)

    if not chunks:
        return UploadResponse(
            document_id=doc_id,
            status="no_text_extracted",
            message="No text could be extracted from the uploaded PDF.",
        )

    texts = [chunk["text"] for chunk in chunks]
    vectors = embedder.embed_texts(texts)

    repo.save_chunks(organization_id, chunks)
    faiss_mgr.add_vectors(organization_id, vectors, chunks)

    return UploadResponse(
        document_id=doc_id,
        status="processed",
        message="Uploaded and processed.",
    )


@app.get("/api/documents/{organization_id}")
def list_documents(organization_id: str):
    docs = repo.list_documents(organization_id)
    return JSONResponse([serialize_document(doc) for doc in docs])


@app.delete("/api/documents/{document_id}")
def delete_document(document_id: str):
    removed = repo.delete_document(document_id)

    if not removed:
        raise HTTPException(status_code=404, detail="Document not found.")

    return {"status": "deleted"}


@app.post("/api/knowledge/query", response_model=QueryResponse)
def query_knowledge(payload: QueryRequest):
    if not faiss_mgr.index_exists(payload.organization_id):
        return QueryResponse(
            answer="I could not find this in the uploaded organizational knowledge base.",
            citations=[],
        )

    q_vec = embedder.embed_texts([payload.question])[0]
    hits = faiss_mgr.search(payload.organization_id, q_vec, top_k=5)

    if not hits:
        return QueryResponse(
            answer="I could not find this in the uploaded organizational knowledge base.",
            citations=[],
        )

    chunks = repo.get_chunks_by_ids(
        payload.organization_id,
        [hit["id"] for hit in hits],
    )

    context_texts = [chunk["text"] for chunk in chunks]

    from .agent import AnswerAgent

    agent = AnswerAgent(openai_api_key=settings.OPENAI_API_KEY)
    answer = agent.answer_question(payload.question, context_texts)

    # Deduplicate citations by (filename, page_number, chunk_index) and limit to top 3
    seen = set()
    unique_citations = []
    for chunk in chunks:
        key = (chunk.get("source_filename"), chunk.get("page_number"), chunk.get("chunk_index"))
        if key not in seen and len(unique_citations) < 3:
            seen.add(key)
            unique_citations.append({
                "document_id": chunk.get("document_id"),
                "filename": chunk.get("source_filename"),
                "page_number": chunk.get("page_number"),
                "chunk_index": chunk.get("chunk_index"),
                "text": chunk.get("text"),
            })

    return QueryResponse(answer=answer, citations=unique_citations)


@app.get("/api/knowledge/summary/{organization_id}")
def knowledge_summary(organization_id: str):
    summary = repo.organization_summary(organization_id)
    return JSONResponse(summary)