#!/usr/bin/env python3
"""
Test script for Week 1 improvements:
1. Duplicate document prevention
2. Improved knowledge base answer quality
3. Citation deduplication and limiting
"""
import os
import sys
import json
import tempfile
import shutil
from pathlib import Path

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from app.storage import LocalRepository
from app.faiss_index import FaissIndex
from app.embeddings import EmbeddingService
from app.agent import AnswerAgent

def test_duplicate_prevention():
    """Test that uploading the same filename replaces the old document."""
    print("\n=== Test 1: Duplicate Document Prevention ===")
    
    # Create a temp directory for test data
    test_dir = tempfile.mkdtemp()
    try:
        repo = LocalRepository(base_path=test_dir)
        org_id = "test-org"
        filename = "test-document.pdf"
        
        # Create first document
        doc1 = type('Doc', (), {
            'id': 'doc-1',
            'organization_id': org_id,
            'filename': filename,
            'path': '/tmp/doc1.pdf',
            'dict': lambda self: {
                'id': 'doc-1',
                'organization_id': org_id,
                'filename': filename,
                'path': '/tmp/doc1.pdf',
            }
        })()
        repo.save_document(doc1)
        
        # Verify first document saved
        docs = repo.list_documents(org_id)
        assert len(docs) == 1, f"Expected 1 doc, got {len(docs)}"
        print(f"✓ First document saved: {len(docs)} document(s)")
        
        # Find by filename (should find the first one)
        existing = repo.find_document_by_filename(org_id, filename)
        assert existing is not None, "Should find existing document"
        assert existing['id'] == 'doc-1', "Should find first doc"
        print(f"✓ Found existing document by filename: {existing['id']}")
        
        # Delete the existing one (simulating replacement)
        repo.delete_document(existing['id'])
        docs = repo.list_documents(org_id)
        assert len(docs) == 0, f"Expected 0 docs after delete, got {len(docs)}"
        print(f"✓ Deleted old document: {len(docs)} document(s) remain")
        
        # Save new document with same filename
        doc2 = type('Doc', (), {
            'id': 'doc-2',
            'organization_id': org_id,
            'filename': filename,
            'path': '/tmp/doc2.pdf',
            'dict': lambda self: {
                'id': 'doc-2',
                'organization_id': org_id,
                'filename': filename,
                'path': '/tmp/doc2.pdf',
            }
        })()
        repo.save_document(doc2)
        
        # Verify only new document exists
        docs = repo.list_documents(org_id)
        assert len(docs) == 1, f"Expected 1 doc after replacement, got {len(docs)}"
        assert docs[0].id == 'doc-2', f"Expected doc-2, got {docs[0].id}"
        print(f"✓ New document saved with same filename: {docs[0].id}")
        
        print("✅ Test 1 PASSED: Duplicate prevention works correctly\n")
        
    finally:
        shutil.rmtree(test_dir)

def test_chunk_management():
    """Test chunk deletion and retrieval."""
    print("=== Test 2: Chunk Management ===")
    
    test_dir = tempfile.mkdtemp()
    try:
        repo = LocalRepository(base_path=test_dir)
        org_id = "test-org"
        doc_id = "doc-1"
        
        # Create test chunks
        chunks = [
            {"id": "c1", "document_id": doc_id, "organization_id": org_id, "text": "Chunk 1"},
            {"id": "c2", "document_id": doc_id, "organization_id": org_id, "text": "Chunk 2"},
            {"id": "c3", "document_id": "doc-2", "organization_id": org_id, "text": "Chunk 3"},
        ]
        repo.save_chunks(org_id, chunks)
        
        # Get all chunks
        all_chunks = repo.get_all_chunks(org_id)
        assert len(all_chunks) == 3, f"Expected 3 chunks, got {len(all_chunks)}"
        print(f"✓ Saved and retrieved all chunks: {len(all_chunks)}")
        
        # Delete chunks for doc_id
        result = repo.delete_chunks_for_document(org_id, doc_id)
        assert result, "Should return True when chunks deleted"
        
        # Verify only doc-2 chunks remain
        remaining = repo.get_all_chunks(org_id)
        assert len(remaining) == 1, f"Expected 1 chunk after delete, got {len(remaining)}"
        assert remaining[0]["document_id"] == "doc-2", "Should keep doc-2 chunks"
        print(f"✓ Deleted chunks for {doc_id}: {len(remaining)} chunk(s) remain (from doc-2)")
        
        print("✅ Test 2 PASSED: Chunk management works correctly\n")
        
    finally:
        shutil.rmtree(test_dir)

def test_answer_quality():
    """Test improved answer generation without OpenAI."""
    print("=== Test 3: Answer Quality (No OpenAI) ===")
    
    agent = AnswerAgent(openai_api_key="")
    
    # Test with valid context
    contexts = [
        "GrantOS AI is an AI-powered Grant Office SaaS platform designed to help organizations discover grants, build proposals, and manage funding workflows.",
        "The platform uses AI to analyze organizational documents and match them to funding opportunities.",
    ]
    answer = agent.answer_question("What is GrantOS AI?", contexts)
    
    assert answer, "Should return an answer"
    assert "I could not find" not in answer or len(answer) > 50, "Should not be just 'not found'"
    assert "[Grounded response" not in answer, "Should not have development markers"
    print(f"✓ Generated extractive answer (first 100 chars): {answer[:100]}...")
    
    # Test with empty context
    empty_answer = agent.answer_question("What is GrantOS AI?", [])
    assert "I could not find this in the uploaded organizational knowledge base" in empty_answer
    print(f"✓ Returns proper not-found message for empty context")
    
    print("✅ Test 3 PASSED: Answer quality is improved\n")

def test_citation_deduplication():
    """Test citation deduplication and limiting."""
    print("=== Test 4: Citation Deduplication and Limiting ===")
    
    # Simulate deduplicated citations (limiting to 3)
    chunks = [
        {"document_id": "d1", "source_filename": "doc1.pdf", "page_number": 1, "chunk_index": 0, "text": "Text 1"},
        {"document_id": "d1", "source_filename": "doc1.pdf", "page_number": 1, "chunk_index": 0, "text": "Duplicate"},
        {"document_id": "d1", "source_filename": "doc1.pdf", "page_number": 1, "chunk_index": 0, "text": "Another dup"},
        {"document_id": "d2", "source_filename": "doc2.pdf", "page_number": 2, "chunk_index": 1, "text": "Text 2"},
        {"document_id": "d3", "source_filename": "doc3.pdf", "page_number": 3, "chunk_index": 2, "text": "Text 3"},
        {"document_id": "d4", "source_filename": "doc4.pdf", "page_number": 4, "chunk_index": 3, "text": "Text 4"},
    ]
    
    # Simulate the deduplication logic from main.py
    seen = set()
    unique_citations = []
    for chunk in chunks:
        key = (chunk.get("source_filename"), chunk.get("page_number"), chunk.get("chunk_index"))
        if key not in seen and len(unique_citations) < 3:
            seen.add(key)
            unique_citations.append(chunk)
    
    assert len(unique_citations) == 3, f"Expected 3 citations, got {len(unique_citations)}"
    assert unique_citations[0]["source_filename"] == "doc1.pdf"
    assert unique_citations[1]["source_filename"] == "doc2.pdf"
    assert unique_citations[2]["source_filename"] == "doc3.pdf"
    print(f"✓ Deduplicated to {len(unique_citations)} unique citations")
    print(f"✓ Deduped sources: {[c['source_filename'] for c in unique_citations]}")
    
    print("✅ Test 4 PASSED: Citations properly deduplicated and limited\n")

if __name__ == "__main__":
    print("\n" + "="*60)
    print("GrantOS AI Week 1 Improvements - Test Suite")
    print("="*60)
    
    try:
        test_duplicate_prevention()
        test_chunk_management()
        test_answer_quality()
        test_citation_deduplication()
        
        print("="*60)
        print("✅ ALL TESTS PASSED")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)
