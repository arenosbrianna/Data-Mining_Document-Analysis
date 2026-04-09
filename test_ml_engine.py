import sys
sys.path.insert(0, 'backend')

from ml_engine import DocumentAnalysisEngine

# Test with sample documents
test_docs = {
    "doc1.txt": "The quick brown fox jumps over the lazy dog. The dog was sleeping.",
    "doc2.txt": "A quick brown fox and a lazy cat sat together quietly.",
}

try:
    engine = DocumentAnalysisEngine()
    engine.ingest_documents(test_docs)
    results = engine.get_analysis_results()
    
    print("✓ Analysis completed successfully")
    print(f"Document count: {results.get('document_count')}")
    print(f"\nKeywords for doc1.txt:")
    for kw in results['keywords']['doc1.txt'][:3]:
        print(f"  - {kw['term']}: {kw.get('count', 'N/A')}x (score: {kw['score']:.4f})")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
