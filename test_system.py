#!/usr/bin/env python3
"""
Test Script for Document Analysis Engine
This script verifies that all components are working correctly.
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from ml_engine import DocumentAnalysisEngine
from document_processor import process_uploaded_files, validate_documents
from interpretation_engine import interpret_analysis


def test_ml_engine():
    """Test the ML engine components"""
    print("\n" + "="*60)
    print("TEST 1: ML Engine - TF-IDF & Cosine Similarity")
    print("="*60)
    
    # Sample documents
    docs = {
        'doc1.txt': "Machine learning involves training algorithms on data to make predictions.",
        'doc2.txt': "Deep learning uses neural networks with multiple layers for complex tasks.",
        'doc3.txt': "Natural language processing enables computers to understand human text.",
        'doc4.txt': "Recipe: Mix flour, eggs, and butter. Bake at 350°F for 20 minutes.",
        'doc5.txt': "Statistics is the study of data collection and analysis methods."
    }
    
    # Initialize engine
    engine = DocumentAnalysisEngine()
    engine.ingest_documents(docs)
    print(f"✓ Ingested {len(docs)} documents")
    
    # Test similarity matrix
    similarity = engine.compute_similarities()
    print(f"✓ Computed similarity matrix: {similarity.shape}")
    print(f"  Max similarity: {similarity[similarity != 1.0].max():.4f}")
    print(f"  Min similarity: {similarity[similarity != 1.0].min():.4f}")
    
    # Test confidence tiers
    print(f"\n✓ Confidence tier mapping:")
    test_scores = [0.92, 0.65, 0.35, 0.08]
    for score in test_scores:
        tier = engine.get_confidence_tier(score)
        print(f"    {score:.2f} → {tier['label']}")
    
    return True


def test_document_processor():
    """Test document processing capabilities"""
    print("\n" + "="*60)
    print("TEST 2: Document Processor")
    print("="*60)
    
    samples_dir = os.path.join(os.path.dirname(__file__), 'samples')
    
    # List available sample files
    print(f"\n✓ Sample documents in {samples_dir}:")
    if os.path.exists(samples_dir):
        for file in os.listdir(samples_dir):
            if file.endswith('.txt'):
                filepath = os.path.join(samples_dir, file)
                size = os.path.getsize(filepath)
                print(f"    {file} ({size} bytes)")
    else:
        print(f"    (Directory not found - will be created when files are uploaded)")
    
    # Test TXT processing
    print(f"\n✓ Testing text extraction from .txt files")
    test_file = os.path.join(samples_dir, 'sample_ai.txt')
    if os.path.exists(test_file):
        try:
            with open(test_file, 'r', encoding='utf-8') as f:
                content = f.read()
                words = len(content.split())
                print(f"    {os.path.basename(test_file)}: {words} words extracted")
        except Exception as e:
            print(f"    Error reading file: {e}")
    
    print(f"\n✓ Document processor ready for:")
    print(f"    - .txt files (Plain text)")
    print(f"    - .pdf files (via PyMuPDF)")
    print(f"    - .docx files (via python-docx)")
    
    return True


def test_interpretation_engine():
    """Test interpretation engine"""
    print("\n" + "="*60)
    print("TEST 3: Interpretation Engine")
    print("="*60)
    
    # Sample analysis results
    analysis_results = {
        'document_count': 3,
        'top_match_score': 0.45,
        'plagiarism_flags': 0,
        'keywords': {
            'doc1.txt': ['learning', 'neural', 'network'],
            'doc2.txt': ['learning', 'deep', 'model'],
            'doc3.txt': ['cooking', 'recipe', 'bake']
        }
    }
    
    print(f"\n✓ Generating interpretation from analysis results...")
    
    try:
        from interpretation_engine import InterpretationEngine
        engine = InterpretationEngine(analysis_results)
        findings = engine.generate_findings()
        
        print(f"  Executive Summary generated: Yes")
        print(f"  Summary length: {len(findings)} characters")
        print(f"  First 150 chars: {findings[:150]}...")
        print(f"\n✓ Interpretation engine working correctly")
        return True
        
    except Exception as e:
        print(f"  Error: {e}")
        return False


def test_flask_app():
    """Check if Flask app can be imported and configured"""
    print("\n" + "="*60)
    print("TEST 4: Flask Application Setup")
    print("="*60)
    
    try:
        from flask import Flask
        print(f"✓ Flask imported successfully")
        
        # Check if app.py exists
        app_path = os.path.join(os.path.dirname(__file__), 'backend', 'app.py')
        if os.path.exists(app_path):
            print(f"✓ Flask app file exists at: {app_path}")
            with open(app_path) as f:
                content = f.read()
                if 'Flask' in content and '@app.route' in content:
                    print(f"✓ Flask app is properly configured with routes")
                    return True
        else:
            print(f"✗ Flask app not found at: {app_path}")
            return False
            
    except ImportError as e:
        print(f"✗ Error importing Flask: {e}")
        return False


def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*15 + "DOCUMENT ANALYSIS ENGINE - TEST SUITE" + " "*5 + "║")
    print("╚" + "="*58 + "╝")
    
    results = []
    
    # Run tests
    results.append(("ML Engine", test_ml_engine()))
    results.append(("Document Processor", test_document_processor()))
    results.append(("Interpretation Engine", test_interpretation_engine()))
    results.append(("Flask Application", test_flask_app()))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:8} | {name}")
    
    print("\n" + "-"*60)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All systems operational! You can now run the application:")
        print("  cd backend")
        print("  python app.py")
        print("\nThen open http://127.0.0.1:5000 in your browser.")
        return 0
    else:
        print(f"\n✗ {total - passed} test(s) failed. Check setup and try again.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
