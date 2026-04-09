import sys
sys.path.insert(0, 'backend')

from ml_engine import DocumentAnalysisEngine
from pathlib import Path

# Read the AI test documents
source_file = Path('samples/ai_source.txt')
plagiarized_file = Path('samples/ai_plagiarized.txt')

if not source_file.exists() or not plagiarized_file.exists():
    print("Test files not found!")
    exit(1)

with open(source_file) as f:
    source_text = f.read()
    
with open(plagiarized_file) as f:
    plagiarized_text = f.read()

print(f"Source document: {len(source_text)} characters")
print(f"Plagiarized document: {len(plagiarized_text)} characters")
print("\n" + "="*60)

# Run analysis
engine = DocumentAnalysisEngine()
docs = {
    "ai_source.txt": source_text,
    "ai_plagiarized.txt": plagiarized_text
}

engine.ingest_documents(docs)
results = engine.get_analysis_results(threshold=0.75)

print(f"\nDocument Count: {results['document_count']}")
print(f"Plagiarism Flags: {results['plagiarism_flags']}")
print(f"Top Match Score: {results['top_match_score']:.4f}")

# Show plagiarism details
if results['plagiarism_details']:
    print("\n🚨 PLAGIARISM DETECTED!")
    for plagiarism in results['plagiarism_details']:
        print(f"\n  Documents: {plagiarism['doc_a']} ↔ {plagiarism['doc_b']}")
        print(f"  Similarity: {plagiarism['similarity']:.4f}")
        print(f"  Severity: {plagiarism['severity']}")
        print(f"\n  From '{plagiarism['doc_a']}':")
        print(f"    {plagiarism['text_a'][:120]}...")
        print(f"\n  Found in '{plagiarism['doc_b']}':")
        print(f"    {plagiarism['text_b'][:120]}...")
else:
    print("\n✓ No plagiarism detected above threshold (0.75)")

# Show confidence scoring
print("\n" + "="*60)
print("\nCONFIDENCE SCORING:")
for item in results['confidence_scoring']:
    print(f"  {item['document']}: {item['score']:.4f} - {item['label']}")
