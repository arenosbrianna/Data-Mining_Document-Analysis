import sys
sys.path.insert(0, 'backend')

from ml_engine import DocumentAnalysisEngine
from pathlib import Path

# Read the test documents
original_file = Path('samples/plagiarism_original.txt')
suspicious_file = Path('samples/plagiarism_suspicious.txt')

if not original_file.exists() or not suspicious_file.exists():
    print("Test files not found!")
    exit(1)

with open(original_file) as f:
    original_text = f.read()
    
with open(suspicious_file) as f:
    suspicious_text = f.read()

print(f"Original document: {len(original_text)} characters")
print(f"Suspicious document: {len(suspicious_text)} characters")
print("\n" + "="*60)

# Run analysis
engine = DocumentAnalysisEngine()
docs = {
    "plagiarism_original.txt": original_text,
    "plagiarism_suspicious.txt": suspicious_text
}

engine.ingest_documents(docs)
results = engine.get_analysis_results(threshold=0.85)

print(f"\nDocument Count: {results['document_count']}")
print(f"Plagiarism Flags: {results['plagiarism_flags']}")
print(f"Top Match Score: {results['top_match_score']:.4f}")

# Show plagiarism details
if results['plagiarism_details']:
    print("\n🚨 PLAGIARISM DETECTED:")
    for plagiarism in results['plagiarism_details']:
        print(f"\n  Document A: {plagiarism['doc_a']}")
        print(f"  Document B: {plagiarism['doc_b']}")
        print(f"  Similarity: {plagiarism['similarity']:.4f}")
        print(f"  Severity: {plagiarism['severity']}")
        print(f"  Paragraph A: {plagiarism['text_a'][:80]}...")
        print(f"  Paragraph B: {plagiarism['text_b'][:80]}...")
else:
    print("\n✓ No plagiarism detected above threshold (0.85)")

# Show confidence scoring
print("\n" + "="*60)
print("\nCONFIDENCE SCORING:")
for item in results['confidence_scoring']:
    print(f"  {item['document']}: {item['score']:.4f} - {item['label']}")
