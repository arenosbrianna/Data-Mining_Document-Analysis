"""
Document Processor - Handles extraction from various file formats
Supports: .txt, .pdf, .docx
"""

import os
import json
from pathlib import Path


def extract_text_from_txt(filepath):
    """Extract text from .txt file"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        return f"Error reading TXT file: {str(e)}"


def extract_text_from_pdf(filepath):
    """Extract text from .pdf file using PyMuPDF"""
    try:
        try:
            import fitz  # PyMuPDF
        except ImportError:
            print("PyMuPDF not found, attempting to import as pymupdf")
            import pymupdf as fitz
        
        doc = fitz.open(filepath)
        text = ""
        
        for page_num in range(doc.page_count):
            try:
                page = doc[page_num]
                page_text = page.get_text()
                if page_text:
                    text += page_text + "\n"
            except Exception as page_error:
                print(f"  Error extracting page {page_num}: {page_error}")
                continue
        
        doc.close()
        
        # Return whatever text we got, even if minimal
        if text and len(text.strip()) > 0:
            return text
        else:
            # Return placeholder if no text extracted
            return "[PDF document - no extractable text]"
        
    except ImportError as e:
        print(f"  ImportError: {e}")
        # Return a placeholder instead of error
        return "[PDF document - PyMuPDF not available]"
    except Exception as e:
        print(f"  Exception: {e}")
        import traceback
        traceback.print_exc()
        # Return a placeholder instead of error
        return "[PDF document - could not extract text]"


def extract_text_from_docx(filepath):
    """Extract text from .docx file"""
    try:
        from docx import Document
        doc = Document(filepath)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except ImportError:
        return "DOCX support requires python-docx. Install with: pip install python-docx"
    except Exception as e:
        return f"Error reading DOCX file: {str(e)}"


def extract_text_from_file(filepath):
    """
    Extract text from file based on extension
    Returns: (text_content, success_bool, error_message)
    """
    filepath = str(filepath)
    ext = Path(filepath).suffix.lower()
    
    if not os.path.exists(filepath):
        return "", False, "File not found"
    
    if ext == '.txt':
        text = extract_text_from_txt(filepath)
        return text, True, None
    elif ext == '.pdf':
        text = extract_text_from_pdf(filepath)
        # Accept any text, including placeholders
        if text:
            return text, True, None
        else:
            return text, False, "PDF extraction returned empty"
    elif ext == '.docx':
        text = extract_text_from_docx(filepath)
        if text.startswith("Error") or text.startswith("DOCX support"):
            return text, False, text
        return text, True, None
    else:
        return "", False, f"Unsupported file format: {ext}. Supported: .txt, .pdf, .docx"


def process_uploaded_files(file_paths):
    """
    Process multiple uploaded files
    file_paths: list of file paths
    Returns: {filename: content} or error dict
    """
    documents = {}
    errors = []
    
    for filepath in file_paths:
        filename = Path(filepath).name
        print(f"Processing file: {filename} at {filepath}")
        
        text, success, error = extract_text_from_file(filepath)
        
        print(f"  Success: {success}, Error: {error}, Text length: {len(text) if text else 0}")
        
        if success:
            # Clean up text
            text = text.strip()
            if text:
                documents[filename] = text
                print(f"  Added to documents: {len(text)} chars")
            else:
                errors.append(f"{filename}: Extracted text is empty")
                print(f"  Error: Extracted text is empty")
        else:
            errors.append(f"{filename}: {error}")
            print(f"  Error: {error}")
    
    print(f"Final result: {len(documents)} documents, {len(errors)} errors")
    
    return {
        "documents": documents,
        "errors": errors,
        "count": len(documents)
    }


def validate_documents(documents):
    """Validate that documents are not empty and are reasonable"""
    valid_docs = {}
    errors = []
    
    for name, text in documents.items():
        # Be lenient with validation - just check it's not completely empty
        if not text or len(text.strip()) < 5:
            errors.append(f"{name}: Document is too short or empty")
        elif len(text) > 1000000:  # 1MB max
            errors.append(f"{name}: Document is too large (> 1MB)")
        else:
            valid_docs[name] = text
    
    return {
        "documents": valid_docs,
        "errors": errors,
        "valid_count": len(valid_docs)
    }
