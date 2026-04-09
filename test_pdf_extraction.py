import fitz
import os

# Get list of files
uploads_path = 'uploads'
files_to_test = []

if os.path.exists(uploads_path):
    files = os.listdir(uploads_path)
    print(f"Files in uploads: {files}")
    
    for file in files:
        if file.endswith('.pdf'):
            filepath = os.path.join(uploads_path, file)
            try:
                doc = fitz.open(filepath)
                text = ""
                for page in doc:
                    text += page.get_text()
                doc.close()
                print(f"\n✓ {file}: Extracted {len(text)} characters")
                print(f"Preview: {text[:300]}")
            except Exception as e:
                print(f"✗ {file}: {e}")
else:
    print(f"Uploads directory not found at {uploads_path}")
