"""
Interpretation Engine - Generates natural language findings and recommendations
Ties together all analysis results into meaningful insights
"""

class InterpretationEngine:
    """Generates intelligent natural language interpretations of analysis results"""
    
    def __init__(self, analysis_results):
        self.results = analysis_results
        
    def generate_findings(self):
        """Generate comprehensive natural language findings"""
        
        if "error" in self.results:
            return self.results["error"]
        
        findings = []
        
        # 1. Document clustering and topic analysis
        clustering_insight = self._analyze_clustering()
        findings.append(clustering_insight)
        
        # 2. Similarity patterns
        similarity_insight = self._analyze_similarities()
        findings.append(similarity_insight)
        
        # 3. Plagiarism Risk Assessment
        plagiarism_insight = self._analyze_plagiarism()
        findings.append(plagiarism_insight)
        
        # 4. Key themes and keywords
        theme_insight = self._analyze_themes()
        findings.append(theme_insight)
        
        # 5. Recommendations
        recommendations = self._generate_recommendations()
        findings.append(recommendations)
        
        return " ".join(findings)
    
    def _analyze_clustering(self):
        """Analyze document clustering from PCA projection"""
        doc_count = self.results.get("document_count", 0)
        top_score = self.results.get("top_match_score", 0)
        
        if top_score > 0.7:
            return f"The document corpus reveals strong thematic clustering, with a maximum similarity score of {top_score:.2f}. This indicates that the {doc_count} documents share substantial topical overlap and related vocabulary."
        elif top_score > 0.4:
            return f"The {doc_count} documents show moderate relatedness (top similarity: {top_score:.2f}), suggesting some shared themes but with distinct individual focuses."
        else:
            return f"The {doc_count} documents are largely distinct, with minimal overlap (top similarity: {top_score:.2f}), indicating diverse topics and independent content."
    
    def _analyze_similarities(self):
        """Analyze pairwise similarities and confidence tiers"""
        confidence = self.results.get("confidence_scoring", [])
        
        if not confidence:
            return "Similarity analysis could not be completed."
        
        highly_similar = sum(1 for c in confidence if c["tier"] == "Highly similar")
        moderately_related = sum(1 for c in confidence if c["tier"] == "Moderately related")
        
        analysis = []
        
        if highly_similar > 0:
            analysis.append(f"{highly_similar} document(s) show highly similar content (≥0.85 match)")
        
        if moderately_related > 0:
            analysis.append(f"{moderately_related} document(s) are moderately related (0.5-0.84 match)")
        
        if analysis:
            return "Confidence scoring reveals: " + ", ".join(analysis) + "."
        else:
            return "Most documents show minimal cross-similarity, suggesting independent content."
    
    def _analyze_plagiarism(self):
        """Analyze plagiarism detection results"""
        flags = self.results.get("plagiarism_details", [])
        plagiarism_count = self.results.get("plagiarism_flags", 0)
        
        if not flags or plagiarism_count == 0:
            return "Plagiarism screening detected no high-similarity paragraph matches. Content integrity appears sound."
        
        high_severity = sum(1 for f in flags if f.get("severity") == "High")
        
        if high_severity > 0:
            return f"Plagiarism screening flagged {plagiarism_count} potential match(es), with {high_severity} rated as high severity. Manual review of flagged pairs is recommended."
        else:
            return f"Plagiarism screening flagged {plagiarism_count} potential match(es) at moderate severity levels. These may indicate common source material or terminology rather than direct plagiarism."
    
    def _analyze_themes(self):
        """Analyze key themes and keywords"""
        top_keywords = self.results.get("top_corpus_keywords", [])
        
        if not top_keywords:
            return "Insufficient data for theme analysis."
        
        keywords_str = ", ".join(top_keywords[:5])
        
        return f"Dominant themes in the corpus revolve around: {keywords_str}. These key terms appear consistently across documents and define the primary subject matter."
    
    def _generate_recommendations(self):
        """Generate actionable recommendations"""
        confidence = self.results.get("confidence_scoring", [])
        flags = self.results.get("plagiarism_details", [])
        
        recommendations = []
        
        # Recommendation based on similarity
        if confidence:
            top_match = confidence[0]
            if top_match["score"] > 0.85:
                recommendations.append(f"Review '{top_match['document']}' as a high-confidence reference match.")
            elif top_match["score"] > 0.5:
                recommendations.append(f"'{top_match['document']}' shares meaningful content overlap with other corpus materials.")
        
        # Recommendation based on plagiarism
        if len(flags) > 0:
            recommendations.append("Conduct detailed paragraph-level review of flagged document pairs for potential overlap.")
        
        if not recommendations:
            recommendations.append("The document corpus is suitable for analysis. No immediate concerns detected.")
        
        return "Recommendations: " + " ".join(recommendations)
    
    def generate_executive_summary(self):
        """Generate a short executive summary"""
        doc_count = self.results.get("document_count", 0)
        plagiarism_flags = self.results.get("plagiarism_flags", 0)
        top_score = self.results.get("top_match_score", 0)
        
        summary = f"Analysis of {doc_count} documents completed. "
        summary += f"Maximum similarity: {top_score:.2f}. "
        
        if plagiarism_flags > 0:
            summary += f"Plagiarism flags: {plagiarism_flags}. "
        else:
            summary += "No plagiarism flags detected. "
        
        summary += "See detailed findings below."
        
        return summary


def interpret_analysis(analysis_results):
    """Convenience function to generate interpretation from results"""
    engine = InterpretationEngine(analysis_results)
    return {
        "summary": engine.generate_executive_summary(),
        "findings": engine.generate_findings()
    }
