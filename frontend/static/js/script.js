/**
 * Document Analysis Engine - Frontend JavaScript
 */

let accumulatedFiles = [];
let plagiarismThreshold = 0.85;

document.addEventListener('DOMContentLoaded', () => {
    setupDragAndDrop();
    setupFileInput();
    setupButtons();
    setupThresholdSlider();
    updateFileCount();
});

/**
 * Setup drag and drop functionality
 */
function setupDragAndDrop() {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.add('dragging');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('dragging');
        }, false);
    });

    dropZone.addEventListener('drop', (e) => {
        handleFiles(e.dataTransfer.files);
    }, false);

    dropZone.addEventListener('click', () => {
        fileInput.click();
    });
}

/**
 * Setup file input handler
 */
function setupFileInput() {
    const fileInput = document.getElementById('file-input');
    fileInput.addEventListener('change', (e) => {
        handleFiles(e.target.files);
    });
}

/**
 * Handle selected or dropped files
 */
function handleFiles(files) {
    const newFiles = Array.from(files);

    if (newFiles.length < 1) {
        showError('Please select at least 1 document');
        return;
    }

    if (accumulatedFiles.length + newFiles.length > 20) {
        showError('Maximum 20 documents allowed total');
        return;
    }

    const validFiles = [];
    const allowedExtensions = ['.txt', '.pdf', '.docx'];
    const existingFileNames = accumulatedFiles.map(f => f.name);

    newFiles.forEach(file => {
        const ext = '.' + file.name.split('.').pop().toLowerCase();
        if (!allowedExtensions.includes(ext)) {
            showError(`Invalid file type: ${file.name}. Allowed: .txt, .pdf, .docx`);
            return;
        }

        if (existingFileNames.includes(file.name)) {
            showError(`File "${file.name}" is already uploaded`);
            return;
        }

        validFiles.push(file);
    });

    if (validFiles.length < 1) {
        showError('At least 1 valid document required');
        return;
    }

    validFiles.forEach(file => {
        uploadSingleFile(file);
    });

    document.getElementById('file-input').value = '';
}

/**
 * Upload a single file
 */
async function uploadSingleFile(file) {
    showLoading(`Uploading ${file.name}...`);

    const formData = new FormData();
    formData.append('files', file);

    try {
        const response = await fetch('/api/upload-single', {
            method: 'POST',
            body: formData
        });

        const text = await response.text();
        let data;
        
        try {
            data = JSON.parse(text);
        } catch (e) {
            console.error('Response text:', text);
            showError(`Server error uploading ${file.name}: ${text.substring(0, 100)}`);
            return;
        }

        if (response.ok && data.success) {
            accumulatedFiles.push(file);
            updateFileList();
            updateFileCount();
            showSuccess(`${file.name} uploaded successfully`);
        } else {
            showError(data.error || `Failed to upload ${file.name}`);
        }
    } catch (error) {
        console.error('Error:', error);
        showError(`Network error uploading ${file.name}: ${error.message}`);
    }
}

/**
 * Update the file list display
 */
function updateFileList() {
    const fileList = document.getElementById('file-list');
    const emptyState = document.getElementById('empty-state');

    if (accumulatedFiles.length === 0) {
        fileList.innerHTML = '';
        emptyState.style.display = 'block';
        return;
    }

    emptyState.style.display = 'none';
    fileList.innerHTML = '';

    accumulatedFiles.forEach((file, index) => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.innerHTML = `
            <span class="file-item-name">${file.name}</span>
            <div class="file-item-actions">
                <button class="file-item-preview" onclick="showPreview('${file.name}', ${index})" title="Preview">👁️</button>
                <button class="file-item-remove" onclick="removeFile(${index})">✕</button>
            </div>
        `;
        fileList.appendChild(fileItem);
    });
}

/**
 * Show document preview
 */
async function showPreview(filename, index) {
    try {
        const response = await fetch(`/api/preview/${encodeURIComponent(filename)}`);
        const data = await response.json();
        
        if (response.ok && data.success) {
            showPreviewModal(data.filename, data.preview, data.full_length);
        } else {
            showError(data.error || 'Could not load preview');
        }
    } catch (error) {
        showError(`Error loading preview: ${error.message}`);
    }
}

/**
 * Show preview modal
 */
function showPreviewModal(filename, preview, fullLength) {
    const modal = document.createElement('div');
    modal.className = 'preview-modal';
    modal.innerHTML = `
        <div class="preview-modal-content">
            <div class="preview-modal-header">
                <h3>${filename}</h3>
                <button class="preview-modal-close" onclick="this.closest('.preview-modal').remove()">✕</button>
            </div>
            <div class="preview-modal-body">
                <p class="preview-text">${escapeHtml(preview)}</p>
                <p class="preview-info">Showing first 500 characters of ${fullLength} total</p>
            </div>
        </div>
    `;
    document.body.appendChild(modal);
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Update file count display
 */
function updateFileCount() {
    document.getElementById('file-count').textContent = accumulatedFiles.length;
    
    const uploadBtn = document.getElementById('upload-btn');
    const btnText = document.getElementById('btn-text');
    
    if (accumulatedFiles.length >= 2) {
        uploadBtn.disabled = false;
        uploadBtn.style.opacity = '1';
        uploadBtn.style.cursor = 'pointer';
        const fileWord = accumulatedFiles.length === 1 ? 'file' : 'files';
        btnText.textContent = `Analyze (${accumulatedFiles.length} ${fileWord})`;
    } else {
        uploadBtn.disabled = true;
        uploadBtn.style.opacity = '0.5';
        uploadBtn.style.cursor = 'not-allowed';
        btnText.textContent = `Analyze (${accumulatedFiles.length} files)`;
    }
}

/**
 * Remove a file from the accumulated list
 */
function removeFile(index) {
    accumulatedFiles.splice(index, 1);
    updateFileList();
    updateFileCount();
}

/**
 * Setup button handlers
 */
function setupButtons() {
    const uploadBtn = document.getElementById('upload-btn');

    uploadBtn.addEventListener('click', uploadAndAnalyze);
}

/**
 * Setup threshold slider
 */
function setupThresholdSlider() {
    const slider = document.getElementById('plagiarism-threshold');
    const valueDisplay = document.getElementById('threshold-value');

    if (!slider) return;

    slider.addEventListener('input', (e) => {
        plagiarismThreshold = parseFloat(e.target.value);
        valueDisplay.textContent = plagiarismThreshold.toFixed(2);
    });
}

/**
 * Upload files and run analysis
 */
async function uploadAndAnalyze() {
    if (accumulatedFiles.length < 2) {
        showError('Please upload at least 2 documents before analyzing');
        return;
    }

    showLoading('Analyzing accumulated documents...');

    const formData = new FormData();
    accumulatedFiles.forEach(file => {
        formData.append('files', file);
    });
    
    formData.append('threshold', plagiarismThreshold.toFixed(2));

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok && data.success) {
            displayResults(data.results);
        } else {
            showError(data.error || 'Analysis failed: ' + JSON.stringify(data));
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Network error: ' + error.message);
    }
}

/**
 * Run sample analysis
 */
async function runSampleAnalysis() {
    showLoading('Loading sample analysis...');

    try {
        const response = await fetch('/api/sample-analysis');
        const data = await response.json();

        if (response.ok && data.success) {
            displayResults(data.results);
        } else {
            showError(data.error || 'Sample analysis failed');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Network error: ' + error.message);
    }
}

/**
 * Display results
 */
function displayResults(results) {
    const resultsSection = document.getElementById('results-section');
    const resultsContainer = document.getElementById('results-container');

    resultsContainer.innerHTML = buildResultsHTML(results);
    resultsSection.style.display = 'block';

    if (results.projection_2d && results.projection_2d.length > 0) {
        setTimeout(() => initializeProjectionPlot(results.projection_2d), 100);
    }

    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

/**
 * Build results HTML
 */
function buildResultsHTML(results) {
    if (!results) {
        return '<div class="result-card"><p>No results available</p></div>';
    }

    let html = '<div class="results-container">';

    html += `
        <div class="result-card">
            <h3>Analysis Summary</h3>
            <div class="stats-row">
                <div class="stat-card">
                    <div class="stat-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
                        <svg viewBox="0 0 24 24" fill="currentColor">
                            <path d="M9 12h6m-6 4h6M9 8h6m-9-4h12a2 2 0 012 2v12a2 2 0 01-2 2H6a2 2 0 01-2-2V6a2 2 0 012-2z"/>
                        </svg>
                    </div>
                    <div class="stat-content">
                        <p class="stat-label">Documents Analyzed</p>
                        <p class="stat-value">${results.document_count || 0}</p>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                        <svg viewBox="0 0 24 24" fill="currentColor">
                            <path d="M12 9v2m0 4v2m0 4v2M6.34 7.34a9 9 0 1112.73 12.73"/>
                        </svg>
                    </div>
                    <div class="stat-content">
                        <p class="stat-label">Plagiarism Flags</p>
                        <p class="stat-value">${results.plagiarism_flags || 0}</p>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                        <svg viewBox="0 0 24 24" fill="currentColor">
                            <path d="M13 10V3L4 14h7v7l9-11h-7z"/>
                        </svg>
                    </div>
                    <div class="stat-content">
                        <p class="stat-label">Top Match Score</p>
                        <p class="stat-value">${results.top_match_score ? (results.top_match_score * 100).toFixed(1) : 0}%</p>
                    </div>
                </div>
            </div>
        </div>
    `;

    if (results.confidence_scoring && results.confidence_scoring.length > 0) {
        html += buildConfidenceTable(results.confidence_scoring);
    }

    if (results.plagiarism_details && results.plagiarism_details.length > 0) {
        html += buildPlagiarismSection(results.plagiarism_details, results.plagiarism_flags);
    }

    if (results.projection_2d && results.projection_2d.length > 0) {
        html += `
            <div class="result-card">
                <h3>2D Topic Mapping</h3>
                <div id="projection-plot" style="width: 100%; height: 500px;"></div>
            </div>
        `;
    }

    if (results.keywords) {
        html += buildKeywordsSection(results);
    }

    if (results.interpretations) {
        html += `
            <div class="result-card">
                <h3>Interpretation & Findings</h3>
                <div style="background: #f8f9fa; padding: 16px; border-radius: 8px; line-height: 1.8;">
                    <p><strong>Summary:</strong></p>
                    <p>${results.interpretations.summary || 'No summary available'}</p>
                    <p style="margin-top: 16px;"><strong>Findings:</strong></p>
                    <p>${results.interpretations.findings || 'No findings available'}</p>
                </div>
            </div>
        `;
    }

    html += '</div>';
    return html;
}

/**
 * Build confidence scoring table
 */
function buildConfidenceTable(confidenceData) {
    let html = `
        <div class="result-card">
            <h3>Confidence Scoring</h3>
            <div style="overflow-x: auto;">
                <table style="width: 100%; border-collapse: collapse;">
                    <thead>
                        <tr style="background: #f8f9fa; border-bottom: 2px solid #ecf0f1;">
                            <th style="padding: 12px; text-align: left; font-weight: 600;">Document</th>
                            <th style="padding: 12px; text-align: center; font-weight: 600;">Score</th>
                            <th style="padding: 12px; text-align: left; font-weight: 600;">Tier</th>
                            <th style="padding: 12px; text-align: left; font-weight: 600;">Explanation</th>
                        </tr>
                    </thead>
                    <tbody>
    `;

    confidenceData.forEach(item => {
        const colorMap = {
            'purple': '#667eea',
            'orange': '#f39c12',
            'yellow': '#f1c40f',
            'gray': '#95a5a6'
        };
        const color = colorMap[item.color] || '#95a5a6';

        html += `
            <tr style="border-bottom: 1px solid #ecf0f1;">
                <td style="padding: 12px; font-weight: 500;">${item.document}</td>
                <td style="padding: 12px; text-align: center;">
                    <span style="background: ${color}; color: white; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 600;">
                        ${(item.score * 100).toFixed(1)}%
                    </span>
                </td>
                <td style="padding: 12px;">${item.tier}</td>
                <td style="padding: 12px; font-size: 13px; color: #7f8c8d;">${item.explanation}</td>
            </tr>
        `;
    });

    html += `
                    </tbody>
                </table>
            </div>
        </div>
    `;

    return html;
}

/**
 * Build plagiarism section
 */
function buildPlagiarismSection(plagiarismDetails, flagCount) {
    let html = `
        <div class="result-card">
            <h3>Plagiarism Detection (${flagCount} flags)</h3>
            <div style="display: flex; flex-direction: column; gap: 12px;">
    `;

    if (plagiarismDetails.length === 0) {
        html += '<p style="color: #27ae60; font-weight: 500;">✓ No plagiarism detected</p>';
    } else {
        plagiarismDetails.forEach(item => {
            const severityColor = item.severity === 'High' ? '#e74c3c' : '#f39c12';
            html += `
                <div style="background: #f8f9fa; padding: 12px; border-radius: 8px; border-left: 3px solid ${severityColor};">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                        <strong>${item.doc_a} ↔ ${item.doc_b}</strong>
                        <span style="background: ${severityColor}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 12px;">
                            ${item.severity}
                        </span>
                    </div>
                    <p style="font-size: 13px; color: #7f8c8d; margin: 0;">
                        Paragraph ${item.para_a} ↔ Paragraph ${item.para_b} | Similarity: ${(item.similarity * 100).toFixed(1)}%
                    </p>
                </div>
            `;
        });
    }

    html += '</div></div>';
    return html;
}

/**
 * Build keywords section
 */
function buildKeywordsSection(results) {
    let html = `
        <div class="result-card">
            <h3>Keyword Analysis</h3>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 16px;">
    `;

    if (results.keywords && typeof results.keywords === 'object') {
        Object.entries(results.keywords).forEach(([doc, keywords]) => {
            html += `
                <div style="background: #f8f9fa; padding: 16px; border-radius: 8px;">
                    <p style="font-weight: 600; margin-bottom: 12px; font-size: 14px;">${doc}</p>
                    <div style="display: flex; flex-direction: column; gap: 8px;">
            `;

            if (Array.isArray(keywords)) {
                keywords.slice(0, 10).forEach(kw => {
                    const score = kw.score || 0;
                    const count = kw.count || Math.round(score * 100);
                    html += `
                        <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px; background: white; border-radius: 6px;">
                            <span style="font-size: 13px; font-weight: 500;">${kw.term || kw}</span>
                            <span style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 600;">
                                ${count}
                            </span>
                        </div>
                    `;
                });
            }

            html += '</div></div>';
        });
    }

    html += '</div></div>';
    return html;
}

/**
 * Initialize 2D projection plot
 */
function initializeProjectionPlot(projectionData) {
    const plotDiv = document.getElementById('projection-plot');
    if (!plotDiv) return;

    const x = projectionData.map(p => p.x);
    const y = projectionData.map(p => p.y);
    const names = projectionData.map(p => p.name);

    const trace = {
        x: x,
        y: y,
        mode: 'markers+text',
        type: 'scatter',
        text: names,
        textposition: 'top center',
        marker: {
            size: 12,
            color: '#1abc9c',
            line: {
                color: '#16a085',
                width: 2
            }
        }
    };

    const layout = {
        title: 'Document Clustering in 2D Space',
        xaxis: { title: 'PC1' },
        yaxis: { title: 'PC2' },
        hovermode: 'closest',
        plot_bgcolor: '#f8f9fa',
        paper_bgcolor: 'white'
    };

    Plotly.newPlot(plotDiv, [trace], layout, { responsive: true });
}

/**
 * Show loading message
 */
function showLoading(message = 'Processing...') {
    const errorContainer = document.getElementById('error-container');
    if (errorContainer) {
        errorContainer.innerHTML = `
            <div class="error-card" style="border-left: 4px solid #3498db; background-color: #ecf7ff;">
                <h3 style="color: #3498db; margin: 0;">⏳ ${message}</h3>
                <div class="spinner" style="margin-left: auto;"></div>
            </div>
        `;
        errorContainer.style.display = 'block';
    }
}

/**
 * Show error message
 */
function showError(message) {
    const errorContainer = document.getElementById('error-container');
    if (errorContainer) {
        errorContainer.innerHTML = `
            <div class="error-card">
                <h3>⚠️ Error</h3>
                <p>${message}</p>
                <button class="btn btn-secondary" onclick="document.getElementById('error-container').style.display = 'none';">Dismiss</button>
            </div>
        `;
        errorContainer.style.display = 'block';
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

/**
 * Show success message
 */
function showSuccess(message) {
    const errorContainer = document.getElementById('error-container');
    if (errorContainer) {
        errorContainer.innerHTML = `
            <div class="error-card" style="border-left: 4px solid #27ae60; background-color: #f1f8f4;">
                <h3 style="color: #27ae60;">✓ Success</h3>
                <p>${message}</p>
                <button class="btn btn-secondary" onclick="document.getElementById('error-container').style.display = 'none';">Dismiss</button>
            </div>
        `;
        errorContainer.style.display = 'block';
        setTimeout(() => {
            if (errorContainer.style.display !== 'none') {
                errorContainer.style.display = 'none';
            }
        }, 3000);
    }
}

/**
 * Scroll to upload section
 */
function scrollToUpload(event) {
    event.preventDefault();
    document.getElementById('upload-section').scrollIntoView({ behavior: 'smooth' });
    updateNavActive(event.target.closest('.nav-btn'));
}

/**
 * Scroll to features section
 */
function scrollToFeatures(event) {
    event.preventDefault();
    const featuresSection = document.getElementById('features-section');
    featuresSection.style.display = 'block';
    featuresSection.scrollIntoView({ behavior: 'smooth' });
    updateNavActive(event.target.closest('.nav-btn'));
}

/**
 * Scroll to results section
 */
function scrollToResults(event) {
    event.preventDefault();
    const resultsSection = document.getElementById('results-section');
    if (resultsSection.style.display !== 'none') {
        resultsSection.scrollIntoView({ behavior: 'smooth' });
        updateNavActive(event.target.closest('.nav-btn'));
    } else {
        showError('No results available yet. Please upload and analyze documents first.');
    }
}

/**
 * Scroll to sample section
 */
function scrollToSample(event) {
    event.preventDefault();
    const sampleSection = document.getElementById('sample-section');
    sampleSection.style.display = 'block';
    sampleSection.scrollIntoView({ behavior: 'smooth' });
    updateNavActive(event.target.closest('.nav-btn'));
}

/**
 * Update active nav button
 */
function updateNavActive(btn) {
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
}

/**
 * Load and run sample analysis
 */
async function loadSampleAnalysis() {
    showLoading('Loading sample analysis...');

    try {
        const response = await fetch('/api/sample-analysis');
        const data = await response.json();

        if (response.ok && data.success) {
            displayResults(data.results);
            // Switch to results section
            document.getElementById('results-section').style.display = 'block';
            document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });
        } else {
            showError(data.error || 'Sample analysis failed');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Network error: ' + error.message);
    }
}
