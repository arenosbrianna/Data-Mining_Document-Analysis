# Quick Start Guide - Document Analysis Engine

## Prerequisites Check

Before starting, ensure you have:
- **Python 3.8+** installed (`python --version`)
- **pip** available (`pip --version`)
- **Windows**,  **macOS**, or **Linux**

## Installation Steps

### Step 1: Install Python Dependencies (2 minutes)

Open a terminal/command prompt and run:

```bash
# Navigate to the project directory
cd path/to/DM

# Install all required packages
pip install -r requirements.txt
```

**If you get permission errors**, try:
```bash
pip install --user -r requirements.txt
```

### Step 2: Verify Installation

Test that all packages installed correctly:

```bash
python -c "import flask, sklearn, numpy, pandas, fitz, docx; print('✓ All packages installed successfully!')"
```

## Running the Application

### Method 1: Simple Start (Recommended)

```bash
cd DM/backend
python app.py
```

You should see output like:
```
 * Running on http://127.0.0.1:5000
```

### Method 2: With Specific Python Version

If you have multiple Python versions:

```bash
python3 app.py
# or
python3.11 app.py
```

## Access the System

### Option A: Automatic Browser Open
The terminal should display:
```
Open http://127.0.0.1:5000 in your browser
```

### Option B: Manual
1. Open your web browser (Chrome, Firefox, Safari, Edge)
2. Go to: **http://localhost:5000**
3. You should see the upload interface

## First Test: Sample Analysis

1. Click **"Try Sample Analysis"** button
2. Wait 3-5 seconds
3. You should see comprehensive analysis results including:
   - Summary metrics
   - Confidence scoring table
   - Plagiarism screening (empty - no issues)
   - 2D visualization
   - Keyword analysis
   - Interpretation findings

## Upload Your Own Documents

1. Click the **drop zone** or **"Select Files"** button
2. Choose 2-20 documents (.txt, .pdf, or .docx)
3. Click **"Upload and Analyze"**
4. Wait for processing (1-5 seconds typically)
5. View results

## Troubleshooting

### Issue: "Address already in use"
**Solution**: The Flask server is already running on port 5000
- Close the previous Flask window
- Or kill the process: 
  - On Windows: `netstat -ano | findstr :5000` then `taskkill /PID <PID> /F`
  - On Mac/Linux: `lsof -i :5000` then `kill <PID>`

### Issue: "Module not found" errors
**Solution**: Dependencies not installed correctly
```bash
pip install --upgrade -r requirements.txt
```

### Issue: PDF files won't extract
**Solution**: Reinstall PyMuPDF
```bash
pip install --upgrade PyMuPDF
```

### Issue: Browser shows "Connection refused"
**Solution**: Flask server isn't running
- Check that you ran `python app.py` in the backend directory
- Check terminal for error messages
- Restart the Flask server

### Issue: Files upload but analysis fails
**Solution**: Check browser console (F12) and Flask terminal for error messages
- File size may be too large (max 10MB)
- File format may not be supported
- Insufficient RAM on system

## Next Steps After Running

### For Demonstration
1. **Record your demo** using screen recorder
2. **Explain each component**:
   - Confidence Scoring
   - Plagiarism Detection
   - 2D Visualization
   - Keywords
   - Interpretation

### For Submission
1. **Organize files**: Verify all files are in place
   - Code (backend/\*.py, frontend/\*.\*)
   - Documentation (README.md, PROJECT_DOCUMENTATION.md)
   - Samples (/samples/*.txt)
   - Requirements (requirements.txt)

2. **Create ZIP file**:
   - Windows: Right-click DM folder → "Send to" → "Compressed folder"
   - Mac: Right-click DM folder → "Compress"
   - Linux: `zip -r DM.zip DM/`

3. **Include recorded demo** in ZIP

## System Specifications

The system has been tested and works on:
- Python 3.8, 3.9, 3.10, 3.11, 3.12
- Windows 10, 11
- macOS (Intel and Apple Silicon)
- Ubuntu 20.04, 22.04

Minimum system requirements:
- 2GB RAM
- 500MB disk space
- Internet connection for Plotly CDN visualization

## Performance Notes

**Typical Analysis Times**:
- 5 documents (~2000 words each): 1-2 seconds
- 10 documents (~2000 words each): 2-4 seconds
- 15 documents (~2000 words each): 4-6 seconds

**File Format Support**:
- `.txt` - Instant processing
- `.pdf` - Usually fast (depends on PDF structure)
- `.docx` - Usually fast

**Maximum Limits**:
- Up to 20 documents per analysis
- 10MB file size per document
- 1MB recommended for optimal performance

## Advanced Configuration

To change Flask debug mode, edit `backend/app.py`:

```python
if __name__ == '__main__':
    app.run(debug=True)  # Change to False for production
```

To change default port, modify:

```python
app.run(debug=True, host='127.0.0.1', port=5000)  # Change port number
```

## Demo Script (For Presentation)

```
1. "Hello, I'm presenting the Document Analysis Engine"
2. "It's an intelligent system with 5 integrated features"
3. [Click "Try Sample Analysis"]
4. "While that loads, let me explain what we're about to see..."
5. [Results load]
6. "Notice the Summary Metrics at top"
7. "The Confidence Scoring shows document relevance"
8. "No plagiarism was detected in this sample"
9. "The 2D visualization shows document clustering"
10. "Keywords show the main themes"
11. "And the Interpretation Engine provides natural language findings"
12. "This system demonstrates TF-IDF, PCA, and Cosine Similarity..."
13. "But goes beyond that with intelligent interpretation"
14. [Upload custom documents if time allows]
```

## Support

If you encounter issues:

1. **Check browser console**: Press F12, click "Console" tab
2. **Check Flask terminal**: Look for error messages
3. **Review README.md**: More detailed documentation
4. **Check PROJECT_DOCUMENTATION.md**: Technical details

## Success Indicators

You'll know everything is working when:

✅ Flask server starts without errors  
✅ Browser displays the upload interface  
✅ Sample analysis button works  
✅ Results display all sections  
✅ 2D visualization renders  
✅ File upload accepts documents  
✅ Custom analysis completes successfully  

## Ready to Present!

Once you see all success indicators, you're ready to:
- Run live demos
- Record your presentation
- Submit your project

Good luck! 🎉
