# Document Analysis Engine

## Overview

A sophisticated, intelligent document analysis system built with Python (Flask backend) and HTML/CSS/JavaScript (frontend). This system integrates five powerful features into one cohesive application:

1. **Confidence Scoring** - Tiered similarity labels for document relevance
2. **Plagiarism Detection** - Paragraph-level comparison across documents
3. **2D Topic Mapping** - Interactive PCA visualization of document clusters
4. **Keyword Recommendation** - TF-IDF based keyword extraction and recommendation
5. **Interpretation Engine** - Natural language findings and recommendations

## Key Features

### Architecture

- **Backend**: Flask application with ML engine
- **Frontend**: Modern responsive web interface with drag-and-drop file upload
- **ML Foundation**: TF-IDF vectorization + Cosine Similarity
- **Visualization**: Interactive Plotly 2D projections

### Supported File Formats

- `.txt` - Text files
- `.pdf` - PDF documents (via PyMuPDF)
- `.docx` - Word documents (via python-docx)

### Analysis Components

#### 1. Confidence Scoring
Documents are compared and assigned confidence tiers based on cosine similarity:
- **Highly similar** (≥0.85): Strong matches
- **Moderately related** (0.5-0.84): Shared themes
- **Loosely connected** (0.2-0.49): Minimal overlap
- **Unrelated** (<0.2): Independent content

#### 2. Plagiarism Screening
- Paragraph-level vectorization and comparison
- Detects potential paraphrases or copied passages
- Severity scoring (High/Medium)
- Configurable similarity threshold

#### 3. 2D Topic Mapping
- Principal Component Analysis (PCA) projection
- Visualizes document relationships in 2D space
- Interactive Plotly visualization
- Documents cluster by topic similarity

#### 4. Keyword Recommender
- Top TF-IDF terms extraction per document
- Corpus-level keyword analysis
- Identifies key themes across documents
- Shows which documents share most keywords

#### 5. Interpretation Engine
- Generates natural language findings
- Summarizes clustering patterns
- Identifies similarity trends
- Assesses plagiarism risk
- Provides actionable recommendations

## Project Structure

```
DM/
├── backend/
│   ├── app.py                  # Flask application
│   ├── ml_engine.py            # ML logic and similarity computation
│   ├── document_processor.py   # File extraction and validation
│   └── interpretation_engine.py # Natural language generation
├── frontend/
│   ├── templates/
│   │   ├── index.html          # Upload interface
│   │   └── results.html        # Results display template
│   └── static/
│       ├── css/
│       │   └── style.css       # Styling
│       └── js/
│           └── script.js       # Frontend logic
├── uploads/                    # Temporary file storage
├── samples/                    # Sample documents (optional)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
cd /path/to/DM
pip install -r requirements.txt
```

### Step 2: Run the Application

```bash
cd backend
python app.py
```

The application will start on `http://127.0.0.1:5000`

### Step 3: Open in Browser

Navigate to: **http://localhost:5000**

## Usage

### Method 1: Upload Your Documents

1. Click in the drop zone or use "Select Files" button
2. Select 2-20 documents (.txt, .pdf, or .docx)
3. Click "Upload and Analyze"
4. Wait for analysis to complete
5. View comprehensive results

### Method 2: Try Sample Analysis

Click **"Try Sample Analysis"** to see the system in action with pre-configured documents:
- `article_ai.txt` - AI article
- `research_ml.txt` - Machine learning research
- `cookbook.txt` - Cooking recipes (intentional outlier)

## Output Report

The analysis produces a comprehensive report with:

### Summary Metrics
- Count of documents analyzed
- Number of plagiarism flags
- Highest similarity score

### Executive Summary
- Quick overview of findings
- Document count and key statistics

### Detailed Findings
- Clustering analysis
- Similarity patterns
- Plagiarism risk assessment
- Key themes identification
- Actionable recommendations

### Confidence Scoring Table
- All documents with similarity scores
- Color-coded confidence tiers
- Explanation for each tier

### Plagiarism Details
- Specific paragraph matches
- Severity indicators
- Similarity percentages
- Location information

### Interactive 2D Topic Map
- PCA projection visualization
- Document clustering representation
- Hover to see document details
- Responsive and interactive

### Keyword Analysis
- Top corpus keywords
- Keywords per document
- Relative importance visualization
- Document-to-keyword relationships

## How It Works (Technical)

### 1. Document Ingestion
```
Documents (.txt, .pdf, .docx) 
    → Text extraction 
    → Validation 
    → Normalization
```

### 2. Vectorization
```
Text documents 
    → Tokenization 
    → TF-IDF vectorization 
    → Feature matrix (500 features max)
```

### 3. Similarity Computation
```
TF-IDF matrix 
    → Cosine similarity 
    → Similarity matrix (all pairs)
    → Confidence tier mapping
```

### 4. PCA Projection
```
High-dimensional TF-IDF vectors 
    → PCA reduction to 2D 
    → Coordinates for visualization
```

### 5. Plagiarism Detection
```
Paragraphs (split by newlines) 
    → Individual vectorization 
    → Pair-wise comparison 
    → Threshold filtering 
    → Severity scoring
```

### 6. Keyword Extraction
```
Document TF-IDF scores 
    → Top N terms per document 
    → Corpus aggregation 
    → Ranking
```

### 7. Interpretation
```
All analysis results 
    → Natural language generation 
    → Pattern recognition 
    → Recommendations 
    → Executive summary
```

## Configuration

### ML Parameters (in `backend/ml_engine.py`)

```python
# TF-IDF Vectorizer
max_features=500          # Maximum vocabulary size
ngram_range=(1, 2)       # Unigrams and bigrams
stop_words='english'     # English stopword removal

# Plagiarism Detection
similarity_threshold=0.85 # Document-level threshold
para_threshold=0.90      # Paragraph-level threshold
```

### Flask Configuration (in `backend/app.py`)

```python
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB per file
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}
```

## API Endpoints

### POST `/api/upload`
Upload documents and receive analysis results
- **Parameters**: Files (multipart/form-data)
- **Returns**: JSON with analysis results

### GET `/api/sample-analysis`
Get sample analysis results
- **Returns**: JSON with pre-computed analysis

### GET `/api/about`
Get system information
- **Returns**: JSON with system details

## Example Results JSON

```json
{
  "document_count": 3,
  "plagiarism_flags": 1,
  "top_match_score": 0.87,
  "confidence_scoring": [
    {
      "document": "document1.txt",
      "score": 0.87,
      "tier": "Highly similar",
      "label": "Highly similar",
      "color": "purple",
      "explanation": "Very strong match - possible paraphrase or direct copy."
    }
  ],
  "plagiarism_details": [
    {
      "doc_a": "document1.txt",
      "doc_b": "document2.txt",
      "para_a": 3,
      "para_b": 7,
      "similarity": 0.91,
      "severity": "High"
    }
  ],
  "projection_2d": [
    {
      "name": "document1.txt",
      "x": -1.5,
      "y": 0.8
    }
  ],
  "keywords": {
    "document1.txt": [
      {"term": "machine", "score": 0.45},
      {"term": "learning", "score": 0.42}
    ]
  },
  "interpretations": {
    "summary": "Analysis of 3 documents completed...",
    "findings": "The document corpus reveals strong thematic clustering..."
  }
}
```

## Advanced Usage

### Custom File Processing
To add support for additional file formats, extend `document_processor.py`:

```python
def extract_text_from_xyz(filepath):
    """Your custom extraction logic"""
    text = ""
    # ... processing ...
    return text
```

### Custom Scoring Thresholds
Modify `ml_engine.py` methods to adjust similarity thresholds:

```python
def get_confidence_tier(self, score):
    if score >= 0.90:  # Change threshold
        return {"tier": "Very High", ...}
```

### Fine-tuning TF-IDF
Adjust vectorizer parameters in `ml_engine.py`:

```python
TfidfVectorizer(
    max_features=1000,      # Increase vocabulary
    ngram_range=(1, 3),     # Add trigrams
    min_df=2, max_df=0.8    # Filter rare terms
)
```

## Troubleshooting

### "No files provided" error
- Ensure at least 2 documents are selected
- Verify files are .txt, .pdf, or .docx format

### Analysis takes too long
- Reduce document size (max 1MB recommended)
- Reduce number of documents
- Reduce max_features in TfidfVectorizer

### PDF extraction fails
- Ensure PyMuPDF is installed: `pip install PyMuPDF -U`
- Some PDFs may have text extraction restrictions

### Low similarity scores
- Verify documents have meaningful text content
- Check that documents are in same language
- Consider document preprocessing

## Performance Notes

- **Processing time**: ~1-5 seconds for 5-10 documents (typical)
- **Max documents**: 20 (configurable in `app.py`)
- **Max file size**: 10MB per file (configurable)
- **Memory usage**: ~200MB for 10 medium documents

## Credits & References

### ML Techniques
- **TF-IDF**: Term Frequency-Inverse Document Frequency (scikit-learn)
- **Cosine Similarity**: Vector space similarity measure
- **PCA**: Principal Component Analysis for dimensionality reduction
- **NLP**: Natural language processing for text extraction

### Libraries
- Flask: Web framework
- scikit-learn: Machine learning and vectorization
- PyMuPDF: PDF text extraction
- python-docx: DOCX file processing
- Plotly: Interactive visualization
- NumPy & Pandas: Data processing

## Demo & Presentation Tips

1. **Start with sample analysis** to show system capabilities quickly
2. **Upload diverse documents** to show clustering effectiveness
3. **Highlight Interpretation Engine** output as key differentiator
4. **Show 2D visualization** to demonstrate PCA projection
5. **Emphasize natural language output** beyond raw scores

## Testing Documents

Sample documents for testing are in the `/samples` directory. You can create your own:

- **Similar documents**: Two articles on same topic
- **Plagiarized documents**: One with paraphrased content from another
- **Diverse documents**: Different topics to show document separation
- **Edge cases**: Very short docs, highly technical docs, etc.

## Future Enhancements

- [ ] Batch processing and scheduling
- [ ] Collaborative/multi-project support
- [ ] Advanced NLP (NER, entity similarity)
- [ ] Semantic similarity (sentence transformers)
- [ ] Export to PDF reports
- [ ] Real-time progress updates with WebSockets
- [ ] Advanced filter options for results
- [ ] Comparison matrices and heatmaps
- [ ] Machine learning model versioning
- [ ] User authentication and access control

## License & Academic Use

This system was developed as an educational project demonstrating:
- Application of machine learning concepts
- Integration of multiple analysis components
- Frontend-backend architecture
- Natural language generation
- Data visualization

For academic use, ensure proper citation and attribution.

## Support

For issues, questions, or improvements:
1. Check the troubleshooting section
2. Review error messages in browser console (F12)
3. Check Flask terminal output for backend errors
4. Verify requirements.txt dependencies are installed

---

**Document Analysis Engine v1.0**  
Built with Python, Flask, scikit-learn, and modern web technologies
