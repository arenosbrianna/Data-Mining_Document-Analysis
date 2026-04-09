"""
Flask Application - Document Analysis Backend
Handles file uploads, processes documents, runs ML analysis, and serves results
"""

from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
import json
from pathlib import Path
import sys

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from ml_engine import DocumentAnalysisEngine
from document_processor import process_uploaded_files, validate_documents, extract_text_from_file
from interpretation_engine import interpret_analysis

# Flask Configuration
app = Flask(__name__, 
    template_folder='../frontend/templates',
    static_folder='../frontend/static'
)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'uploads')
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve the main upload interface"""
    return render_template('index.html')


@app.route('/api/preview/<filename>', methods=['GET'])
def preview_document(filename):
    """Get a preview of an uploaded document"""
    try:
        filename = secure_filename(filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return jsonify({"error": "File not found"}), 404
        
        # Extract text
        text, success, error = extract_text_from_file(filepath)
        
        if not success:
            return jsonify({"error": f"Could not preview file: {error}"}), 400
        
        # Return first 500 characters as preview
        preview = text[:500] if text else "[No text content]"
        
        return jsonify({
            "success": True,
            "filename": filename,
            "preview": preview,
            "full_length": len(text),
            "preview_length": len(preview)
        }), 200
    
    except Exception as e:
        return jsonify({"error": f"Error previewing file: {str(e)}"}), 500


@app.route('/api/upload-single', methods=['POST'])
def upload_single_file():
    """Handle file upload and storage"""
    
    try:
        if 'files' not in request.files:
            return jsonify({"error": "No files provided"}), 400
        
        files = request.files.getlist('files')
        
        if len(files) < 1:
            return jsonify({"error": "No files provided"}), 400
        
        # Process each file
        for file in files:
            if not file or not file.filename:
                return jsonify({"error": "Invalid file"}), 400
            
            if not allowed_file(file.filename):
                return jsonify({
                    "error": f"Invalid file type: {file.filename}. Allowed: .txt, .pdf, .docx"
                }), 400
            
            # Save uploaded file
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Quick validation - just check if file exists and has content
            if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
                try:
                    os.remove(filepath)
                except:
                    pass
                return jsonify({
                    "error": f"File {file.filename} is empty or could not be saved"
                }), 400
        
        return jsonify({
            "success": True,
            "message": "Files uploaded successfully"
        }), 200
    
    except Exception as e:
        print(f"Error in upload_single_file: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "error": f"Server error: {str(e)}"
        }), 500


@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Handle file uploads and analysis"""
    
    # Check if files are provided
    if 'files' not in request.files:
        return jsonify({"error": "No files provided"}), 400
    
    files = request.files.getlist('files')
    
    if len(files) < 1:
        return jsonify({"error": "No files provided"}), 400
    
    # Process each file
    for file in files:
        if not file or not file.filename:
            return jsonify({"error": "Invalid file"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                "error": f"Invalid file type: {file.filename}. Allowed: .txt, .pdf, .docx"
            }), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process document
        result = process_uploaded_files([filepath])
        
        if result["errors"]:
            try:
                os.remove(filepath)
            except:
                pass
            return jsonify({
                "error": f"File {file.filename} could not be processed"
            }), 400
        
        # Validate document
        validation = validate_documents(result["documents"])
        
        if validation["errors"]:
            try:
                os.remove(filepath)
            except:
                pass
            return jsonify({
                "error": f"Document {file.filename} failed validation"
            }), 400
    
    return jsonify({
        "success": True,
        "message": "Files uploaded successfully"
    }), 200


def upload_files():
    """Handle file uploads and analysis"""
    
    # Check if files are provided
    if 'files' not in request.files:
        return jsonify({"error": "No files provided"}), 400
    
    files = request.files.getlist('files')
    
    if len(files) < 1:
        return jsonify({"error": "At least 1 document required"}), 400
    
    if len(files) > 20:
        return jsonify({"error": "Maximum 20 documents allowed"}), 400
    
    # Save uploaded files
    saved_paths = []
    for file in files:
        if file and file.filename:
            if not allowed_file(file.filename):
                return jsonify({
                    "error": f"Invalid file type: {file.filename}. Allowed: .txt, .pdf, .docx"
                }), 400
            
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            saved_paths.append(filepath)
    
    if not saved_paths:
        return jsonify({"error": "No valid files uploaded"}), 400
    
    # Process documents
    result = process_uploaded_files(saved_paths)
    
    if result["errors"]:
        return jsonify({
            "error": "Some files could not be processed",
            "details": result["errors"]
        }), 400
    
    # Validate documents
    validation = validate_documents(result["documents"])
    
    if validation["errors"]:
        return jsonify({
            "error": "Some documents failed validation",
            "details": validation["errors"]
        }), 400
    
    if len(validation["documents"]) < 1:
        return jsonify({
            "error": "At least 1 valid document required"
        }), 400
    
    # Get plagiarism threshold from request (default 0.85)
    threshold = request.form.get('threshold', 0.85)
    try:
        threshold = float(threshold)
        if not (0.70 <= threshold <= 0.99):
            threshold = 0.85
    except (ValueError, TypeError):
        threshold = 0.85
    
    # Run analysis
    try:
        engine = DocumentAnalysisEngine()
        engine.ingest_documents(validation["documents"])
        analysis_results = engine.get_analysis_results(threshold=threshold)
        
        # Get interpretations
        interpretations = interpret_analysis(analysis_results)
        
        # Add interpretations to results
        analysis_results["interpretations"] = interpretations
        analysis_results["plagiarism_threshold"] = threshold
        
        # Clean up uploaded files
        for filepath in saved_paths:
            try:
                os.remove(filepath)
            except:
                pass
        
        return jsonify({
            "success": True,
            "results": analysis_results
        }), 200
        
    except Exception as e:
        # Clean up on error
        for filepath in saved_paths:
            try:
                os.remove(filepath)
            except:
                pass
        
        return jsonify({
            "error": f"Analysis failed: {str(e)}"
        }), 500


@app.route('/api/sample-analysis', methods=['GET'])
def sample_analysis():
    """Return a sample analysis result for demo purposes"""
    
    # Get threshold from query parameter
    threshold = request.args.get('threshold', 0.85)
    try:
        threshold = float(threshold)
        if not (0.70 <= threshold <= 0.99):
            threshold = 0.85
    except (ValueError, TypeError):
        threshold = 0.85
    
    sample_docs = {
        "source_material.txt": """The Revolutionary Impact of Artificial Intelligence

Deep learning networks are inspired by biological neural systems found in the human brain. These networks consist of multiple layers that process information sequentially through interconnected nodes. The ability of deep learning to automatically extract features has revolutionized computer vision and natural language processing tasks worldwide.

Supervised learning methods form the foundation of most modern AI applications today. Classification and regression are two primary supervised learning tasks that practitioners use extensively. The model learns to map input features to corresponding output labels based on the training examples provided during the learning process.

Convolutional neural networks process visual information by applying filters across images. Recurrent networks handle sequential data through feedback connections that maintain internal state. Transformer architectures use attention mechanisms to focus on relevant parts of the input sequence.""",
        
        "suspicious_document.txt": """An Overview of Machine Learning Systems

Supervised learning methods form the foundation of most modern AI applications today. Classification and regression are two primary supervised learning tasks that practitioners use extensively. The model learns to map input features to corresponding output labels based on the training examples provided during the learning process.

Deep learning networks are inspired by biological neural systems found in the human brain. These networks consist of multiple layers that process information sequentially through interconnected nodes. The ability of deep learning to automatically extract features has revolutionized computer vision and natural language processing tasks worldwide.

Image analysis with CNNs and sequence processing with RNNs enables diverse applications. Large scale training requires significant computational resources and optimization techniques. Modern architectures achieve state of the art performance across multiple benchmark datasets.""",
        
        "comparison_text.txt": """Natural Language Processing and Computer Vision

Text analysis involves breaking documents into tokens and identifying linguistic patterns within the data. Sentiment classification determines whether opinions expressed are positive negative or neutral in nature. Named entity recognition identifies specific real world objects mentioned in textual content like people places and organizations.

Computer vision tasks include object detection image segmentation and action recognition from video streams. Transfer learning enables rapid adaptation of pretrained models to new specialized domains. Generative models create novel content including images video and synthetic text based on learned distributions."""
    }
    
    try:
        engine = DocumentAnalysisEngine()
        engine.ingest_documents(sample_docs)
        analysis_results = engine.get_analysis_results(threshold=threshold)
        interpretations = interpret_analysis(analysis_results)
        analysis_results["interpretations"] = interpretations
        analysis_results["plagiarism_threshold"] = threshold
        
        return jsonify({
            "success": True,
            "results": analysis_results
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/results', methods=['POST'])
def display_results():
    """Receive analysis results and return formatted display"""
    data = request.get_json()
    
    if not data or "results" not in data:
        return jsonify({"error": "No analysis results provided"}), 400
    
    results = data["results"]
    
    # The results should already have all the data needed
    return jsonify({
        "success": True,
        "html": render_template('results.html', results=results)
    }), 200


@app.route('/about')
def about():
    """About page"""
    return jsonify({
        "title": "Document Analysis Engine",
        "description": "Intelligent document analysis using TF-IDF, PCA, and cosine similarity",
        "features": [
            "Confidence Scoring with tiered labels",
            "Plagiarism Detection at paragraph level",
            "2D Topic Mapping with PCA projection",
            "Keyword Recommendation System",
            "Natural Language Interpretation Engine"
        ]
    }), 200


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file size limit exceeded"""
    return jsonify({"error": "File too large. Maximum 10MB per file."}), 413


@app.errorhandler(500)
def internal_error(error):
    """Handle server errors"""
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    # Set up logging
    import logging
    logging.basicConfig(level=logging.INFO)
    
    # Run in debug mode
    app.run(debug=True, host='127.0.0.1', port=5000)
