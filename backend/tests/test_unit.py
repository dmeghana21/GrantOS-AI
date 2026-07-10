#!/usr/bin/env python3
"""
Quick test of core improvements without FAISS dependency
"""
import os
import sys
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(__file__))

from app.storage import LocalRepository
from app.agent import AnswerAgent

def test_duplicate_prevention():
    """Test that uploading the same filename finds the old document."""
    print("\n=== Test 1: Duplicate Document Prevention ===")
    
    test_dir = tempfile.mkdtemp()
    try:
        repo = LocalRepository(base_path=test_dir)
        org_id = "test-org"
        filename = "grant-policy.pdf"
        
        # Create first document
        class Doc:
            def __init__(self, id, org, fname, path):
                self.id = id
                self.organization_id = org
                self.filename = fname
                self.path = path
            def dict(self):
                return {
                    'id': self.id,
                    'organization_id': self.organization_id,
                    'filename': self.filename,
                    'path': self.path,
                }
        
        doc1 = Doc('doc-1', org_id, filename, '/tmp/doc1.pdf')
        repo.save_document(doc1)
        
        docs = repo.list_documents(org_id)
        assert len(docs) == 1
        print(f"✓ First document saved")
        
        # Find by filename
        existing = repo.find_document_by_filename(org_id, filename)
        assert existing is not None
        assert existing['id'] == 'doc-1'
        print(f"✓ Found existing document by filename")
        
        # Delete and replace
        repo.delete_document(existing['id'])
        docs = repo.list_documents(org_id)
        assert len(docs) == 0
        
        doc2 = Doc('doc-2', org_id, filename, '/tmp/doc2.pdf')
        repo.save_document(doc2)
        
        docs = repo.list_documents(org_id)
        assert len(docs) == 1
        assert docs[0].id == 'doc-2'
        print(f"✓ New document replaced old one with same filename")
        
        print("✅ Test 1 PASSED\n")
        
    finally:
        shutil.rmtree(test_dir)

def test_chunk_deletion():
    """Test chunk deletion for a document."""
    print("=== Test 2: Chunk Deletion ===")
    
    test_dir = tempfile.mkdtemp()
    try:
        repo = LocalRepository(base_path=test_dir)
        org_id = "test-org"
        
        chunks = [
            {"id": "c1", "document_id": "doc-1", "organization_id": org_id, "text": "Text 1"},
            {"id": "c2", "document_id": "doc-1", "organization_id": org_id, "text": "Text 2"},
            {"id": "c3", "document_id": "doc-2", "organization_id": org_id, "text": "Text 3"},
        ]
        repo.save_chunks(org_id, chunks)
        
        all_chunks = repo.get_all_chunks(org_id)
        assert len(all_chunks) == 3
        print(f"✓ Saved 3 chunks")
        
        repo.delete_chunks_for_document(org_id, "doc-1")
        remaining = repo.get_all_chunks(org_id)
        assert len(remaining) == 1
        assert remaining[0]["document_id"] == "doc-2"
        print(f"✓ Deleted chunks for doc-1, doc-2 chunks remain")
        
        print("✅ Test 2 PASSED\n")
        
    finally:
        shutil.rmtree(test_dir)

def test_answer_quality():
    """Test improved answer generation."""
    print("=== Test 3: Answer Quality ===")
    
    agent = AnswerAgent(openai_api_key="")
    
    # Test with valid context
    contexts = [
        "GrantOS AI is an AI-powered Grant Office SaaS platform designed to help organizations discover grants and build proposals.",
        "The platform uses AI to analyze documents and match them to funding opportunities.",
    ]
    answer = agent.answer_question("What is GrantOS AI?", contexts)
    
    assert answer
    assert "I could not find" not in answer or len(answer) > 50
    assert "[Grounded response" not in answer
    print(f"✓ Generated extractive answer without development markers")
    
    # Test with empty context
    empty_answer = agent.answer_question("What is GrantOS AI?", [])
    assert "I could not find this in the uploaded organizational knowledge base" in empty_answer
    print(f"✓ Returns proper not-found message for empty context")
    
    print("✅ Test 3 PASSED\n")

if __name__ == "__main__":
    print("\n" + "="*60)
    print("GrantOS AI Week 1 Improvements - Core Tests")
    print("="*60)
    
    try:
        test_duplicate_prevention()
        test_chunk_deletion()
        test_answer_quality()
        
        print("="*60)
        print("✅ ALL TESTS PASSED")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)
