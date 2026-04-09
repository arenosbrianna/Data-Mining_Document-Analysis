"""
Machine Learning Engine for Document Analysis
Handles TF-IDF, PCA projection, similarity computation, and plagiarism detection
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import cosine_similarity
from itertools import combinations
import json


class DocumentAnalysisEngine:
    """Main ML engine for document analysis"""
    
    def __init__(self):
        self.vectorizer = None
        self.tfidf_matrix = None
        self.pca = None
        self.documents = {}
        self.doc_names = []
        self.similarities = None
        self.confidence_tiers = {}
        
    def ingest_documents(self, doc_dict):
        """
        Ingest documents for analysis
        doc_dict: {doc_name: doc_text}
        """
        self.documents = doc_dict
        self.doc_names = list(doc_dict.keys())
        
        # Create and fit TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            max_features=500,
            stop_words='english',
            lowercase=True,
            ngram_range=(1, 2)  # Unigrams and bigrams
        )
        
        doc_texts = [doc_dict[name] for name in self.doc_names]
        self.tfidf_matrix = self.vectorizer.fit_transform(doc_texts)
        
    def compute_similarities(self):
        """Compute cosine similarity matrix between all documents"""
        similarity_matrix = cosine_similarity(self.tfidf_matrix)
        self.similarities = similarity_matrix
        return similarity_matrix
    
    def get_confidence_tier(self, score):
        """Map similarity score to confidence tier"""
        if score >= 0.85:
            return {
                "tier": "Highly similar",
                "label": "Highly similar",
                "color": "purple",
                "explanation": "Very strong match - possible paraphrase or direct copy."
            }
        elif score >= 0.5:
            return {
                "tier": "Moderately related",
                "label": "Moderately related",
                "color": "amber",
                "explanation": "Documents share common themes or terminology."
            }
        elif score >= 0.2:
            return {
                "tier": "Loosely connected",
                "label": "Loosely connected",
                "color": "gray",
                "explanation": "Minimal overlap; different focus areas."
            }
        else:
            return {
                "tier": "Unrelated",
                "label": "Unrelated",
                "color": "gray",
                "explanation": "No significant similarity detected."
            }
    
    def perform_pca_projection(self):
        """Project TF-IDF vectors to 2D using PCA"""
        if self.tfidf_matrix.shape[0] < 2:
            # If only 1 document, just return dummy coordinates
            return np.array([[0, 0]])
        
        # Use min(2, n_features) components to avoid error
        n_components = min(2, self.tfidf_matrix.shape[1])
        self.pca = PCA(n_components=n_components)
        coords = self.pca.fit_transform(self.tfidf_matrix.toarray())
        
        # If only 1 component was fit (rare), pad with zeros
        if coords.shape[1] == 1:
            coords = np.column_stack([coords, np.zeros(coords.shape[0])])
        
        return coords
    
    def extract_keywords(self, doc_idx, top_n=10):
        """Extract top TF-IDF keywords for a document with word frequency counts"""
        feature_names = self.vectorizer.get_feature_names_out()
        tfidf_scores = self.tfidf_matrix[doc_idx].toarray().flatten()
        top_indices = np.argsort(tfidf_scores)[-top_n:][::-1]
        
        # Get document text for counting word frequencies
        doc_text = self.documents[self.doc_names[doc_idx]].lower()
        
        keywords = []
        for idx in top_indices:
            if tfidf_scores[idx] > 0:
                term = feature_names[idx]
                # Count occurrences of this term in the document
                word_count = doc_text.count(term)
                
                keywords.append({
                    "term": term,
                    "score": float(tfidf_scores[idx]),
                    "count": word_count
                })
        return keywords
    
    def get_top_keywords_corpus(self, top_n=8):
        """Get top keywords across entire corpus"""
        feature_names = self.vectorizer.get_feature_names_out()
        # Sum TF-IDF scores across all documents
        tfidf_sums = np.asarray(self.tfidf_matrix.sum(axis=0)).flatten()
        top_indices = np.argsort(tfidf_sums)[-top_n:][::-1]
        
        keywords = []
        for idx in top_indices:
            if tfidf_sums[idx] > 0:
                keywords.append(feature_names[idx])
        return keywords
    
    def detect_plagiarism(self, similarity_threshold=0.75, para_threshold=0.80):
        """
        Detect potential plagiarism by comparing paragraphs
        Returns list of suspicious pairs with details and paragraph content
        Checks all document pairs and performs paragraph-level analysis
        Severity levels:
        - High: 0.80-0.94 (probable paraphrase)
        - Critical: 0.95+ (likely direct copy)
        """
        suspicious_pairs = []
        
        for doc_i in range(len(self.doc_names)):
            for doc_j in range(doc_i + 1, len(self.doc_names)):
                similarity_score = self.similarities[doc_i][doc_j]
                
                # Get paragraphs for detailed comparison (check all pairs, not just high similarity)
                doc_i_text = self.documents[self.doc_names[doc_i]]
                doc_j_text = self.documents[self.doc_names[doc_j]]
                
                paragraphs_i = [p.strip() for p in doc_i_text.split('\n') if p.strip()]
                paragraphs_j = [p.strip() for p in doc_j_text.split('\n') if p.strip()]
                
                # Find most similar paragraphs
                if paragraphs_i and paragraphs_j:
                    para_vectorizer = TfidfVectorizer(stop_words='english', lowercase=True, min_df=1)
                    all_paras = paragraphs_i + paragraphs_j
                    para_matrix = para_vectorizer.fit_transform(all_paras)
                    para_sim = cosine_similarity(para_matrix)
                    
                    # Find top matches
                    for pi in range(len(paragraphs_i)):
                        for pj_idx in range(len(paragraphs_j)):
                            para_score = para_sim[pi][len(paragraphs_i) + pj_idx]
                            # Flag if paragraphs match above threshold, even if document similarity is lower
                            if para_score >= para_threshold:
                                # Determine severity based on paragraph score
                                if para_score >= 0.95:
                                    severity = "Critical"
                                elif para_score >= 0.80:
                                    severity = "High"
                                else:
                                    severity = "Medium"
                                
                                suspicious_pairs.append({
                                    "doc_a": self.doc_names[doc_i],
                                    "doc_b": self.doc_names[doc_j],
                                    "para_a": pi + 1,
                                    "para_b": pj_idx + 1,
                                    "text_a": paragraphs_i[pi][:200],  # First 200 chars
                                    "text_b": paragraphs_j[pj_idx][:200],  # First 200 chars
                                    "full_text_a": paragraphs_i[pi],  # Full paragraph text
                                    "full_text_b": paragraphs_j[pj_idx],  # Full paragraph text
                                    "similarity": float(para_score),
                                    "severity": severity
                                })
        
        return suspicious_pairs[:5]  # Return top 5 suspicious pairs
    
    def get_analysis_results(self, threshold=0.85):
        """Compile all analysis results"""
        if len(self.doc_names) < 2:
            return {
                "error": "At least 2 documents required for analysis"
            }
        
        # Compute all analyses
        similarity_matrix = self.compute_similarities()
        pca_coords = self.perform_pca_projection()
        
        # Calculate word counts for each document
        word_counts = {}
        for doc_name, text in self.documents.items():
            word_counts[doc_name] = len(text.split())
        
        # Build confidence scoring results
        confidence_data = []
        for i, doc_name in enumerate(self.doc_names):
            best_match_score = 0
            for j, other_name in enumerate(self.doc_names):
                if i != j:
                    score = similarity_matrix[i][j]
                    if score > best_match_score:
                        best_match_score = score
            
            tier_info = self.get_confidence_tier(best_match_score)
            confidence_data.append({
                "document": doc_name,
                "score": float(best_match_score),
                "tier": tier_info["tier"],
                "label": tier_info["label"],
                "color": tier_info["color"],
                "explanation": tier_info["explanation"]
            })
        
        # Sort by score descending
        confidence_data.sort(key=lambda x: x["score"], reverse=True)
        
        # Get keywords for each document
        keyword_data = {}
        for i, doc_name in enumerate(self.doc_names):
            keyword_data[doc_name] = self.extract_keywords(i, top_n=6)
        
        # Get top corpus keywords
        top_keywords = self.get_top_keywords_corpus(top_n=8)
        
        # Detect plagiarism using the provided threshold
        plagiarism_flags = self.detect_plagiarism(similarity_threshold=threshold)
        
        # Prepare 2D projection data
        projection_data = []
        for i, doc_name in enumerate(self.doc_names):
            projection_data.append({
                "name": doc_name,
                "x": float(pca_coords[i][0]),
                "y": float(pca_coords[i][1])
            })
        
        # Return comprehensive results
        return {
            "document_count": len(self.doc_names),
            "plagiarism_flags": len(plagiarism_flags),
            "top_match_score": float(confidence_data[0]["score"]) if confidence_data else 0,
            "confidence_scoring": confidence_data,
            "plagiarism_details": plagiarism_flags,
            "projection_2d": projection_data,
            "keywords": keyword_data,
            "top_corpus_keywords": top_keywords,
            "word_counts": word_counts,
            "similarity_matrix": similarity_matrix.tolist()
        }
