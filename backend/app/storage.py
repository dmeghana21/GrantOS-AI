import os
import json
from typing import List, Dict
from uuid import uuid4


class LocalRepository:
    """Simple local JSON repository for Week 1. Replace with Supabase persistence in production."""

    def __init__(self, base_path: str = "./data"):
        self.base = os.path.abspath(base_path)
        os.makedirs(self.base, exist_ok=True)
        self.docs_file = os.path.join(self.base, "documents.json")
        self.chunks_dir = os.path.join(self.base, "chunks")
        os.makedirs(self.chunks_dir, exist_ok=True)
        if not os.path.exists(self.docs_file):
            with open(self.docs_file, "w") as f:
                json.dump([], f)

    def _read_docs(self):
        with open(self.docs_file, "r") as f:
            return json.load(f)

    def _write_docs(self, docs):
        with open(self.docs_file, "w") as f:
            json.dump(docs, f, indent=2)

    def find_document_by_filename(self, organization_id: str, filename: str):
        """Find existing document with same org_id and filename."""
        docs = self._read_docs()
        for d in docs:
            if d.get("organization_id") == organization_id and d.get("filename") == filename:
                return d
        return None

    def save_document(self, doc):
        docs = self._read_docs()
        docs.append(doc.dict())
        self._write_docs(docs)

    def list_documents(self, organization_id: str):
        docs = self._read_docs()
        return [type('D', (), d)() for d in docs if d.get("organization_id") == organization_id]

    def delete_document(self, document_id: str) -> bool:
        """Delete document metadata, its PDF file, and all associated chunks."""
        docs = self._read_docs()
        doc_to_delete = None
        for d in docs:
            if d.get("id") == document_id:
                doc_to_delete = d
                docs.remove(d)
                self._write_docs(docs)
                break
        
        if not doc_to_delete:
            return False
        
        # Delete PDF file if it exists
        pdf_path = doc_to_delete.get("path")
        if pdf_path and os.path.exists(pdf_path):
            try:
                os.remove(pdf_path)
            except Exception:
                pass
        
        # Delete chunks for this document
        org_id = doc_to_delete.get("organization_id")
        self.delete_chunks_for_document(org_id, document_id)
        return True

    def chunk_text(self, text: str, organization_id: str, document_id: str, page_number: int, source_filename: str) -> List[Dict]:
        # naive chunking by characters
        max_chars = 1000
        overlap = 200
        chunks = []
        i = 0
        idx = 0
        while i < len(text):
            chunk_text = text[i:i+max_chars]
            chunks.append({
                "id": str(uuid4()),
                "organization_id": organization_id,
                "document_id": document_id,
                "page_number": page_number,
                "chunk_index": idx,
                "source_filename": source_filename,
                "text": chunk_text,
            })
            idx += 1
            i += max_chars - overlap
        return chunks

    def save_chunks(self, organization_id: str, chunks: List[Dict]):
        path = os.path.join(self.chunks_dir, f"chunks_{organization_id}.json")
        existing = []
        if os.path.exists(path):
            with open(path, "r") as f:
                existing = json.load(f)
        existing.extend(chunks)
        with open(path, "w") as f:
            json.dump(existing, f, indent=2)

    def get_chunks_by_ids(self, organization_id: str, ids):
        path = os.path.join(self.chunks_dir, f"chunks_{organization_id}.json")
        if not os.path.exists(path):
            return []
        with open(path, "r") as f:
            all_chunks = json.load(f)
        id_set = set(ids)
        return [c for c in all_chunks if c.get("id") in id_set]

    def delete_chunks_for_document(self, organization_id: str, document_id: str) -> bool:
        """Delete all chunks belonging to a document."""
        path = os.path.join(self.chunks_dir, f"chunks_{organization_id}.json")
        if not os.path.exists(path):
            return False
        with open(path, "r") as f:
            all_chunks = json.load(f)
        filtered = [c for c in all_chunks if c.get("document_id") != document_id]
        with open(path, "w") as f:
            json.dump(filtered, f, indent=2)
        return len(all_chunks) != len(filtered)

    def get_all_chunks(self, organization_id: str) -> List[Dict]:
        """Get all chunks for an organization."""
        path = os.path.join(self.chunks_dir, f"chunks_{organization_id}.json")
        if not os.path.exists(path):
            return []
        with open(path, "r") as f:
            return json.load(f)

    def organization_summary(self, organization_id: str):
        path = os.path.join(self.chunks_dir, f"chunks_{organization_id}.json")
        count = 0
        if os.path.exists(path):
            with open(path, "r") as f:
                count = len(json.load(f))
        doc_count = len(self.list_documents(organization_id))
        return {"organization_id": organization_id, "documents_count": doc_count, "chunks_count": count}
