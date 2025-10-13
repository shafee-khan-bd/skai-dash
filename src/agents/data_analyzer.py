"""
Library-First Data Analyzer Agent
Uses rule-based analysis with minimal AI assistance for efficiency
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))

from typing import Dict, List, Any, Optional
import pandas as pd
from data_classifier import DataClassifier
from core.ai_client import AIClient


class LibraryFirstDataAnalyzer:
    """Library-first data analyzer with minimal AI usage"""
    
    def __init__(self, ai_client: Optional[AIClient] = None):
        self.data_classifier = DataClassifier()
        self.ai_client = ai_client
        self.analysis_cache = {}
    
    def analyze_dataset(self, df: pd.DataFrame, filename: str = None) -> Dict[str, Any]:
        """
        Analyze dataset using library-first approach with minimal AI assistance
        
        Args:
            df: Pandas DataFrame to analyze
            filename: Name of the uploaded file
            
        Returns:
            Dictionary containing comprehensive analysis results
        """
        # 90% Library-based analysis
        data_classification = self.data_classifier.classify_data(df, filename)
        
        # 10% AI enhancement for complex insights only
        ai_insights = self._get_ai_insights_if_needed(data_classification)
        
        # Detect confounders with AI (for Smart Plot feature)
        confounders = self._detect_confounders_with_ai(data_classification)
        
        # Combine results
        analysis_result = {
            "data_classification": data_classification,
            "ai_insights": ai_insights,
            "confounders": confounders,  # ← NEW! For Smart Plot
            "analysis_timestamp": pd.Timestamp.now().isoformat(),
            "analysis_method": "library_first"
        }
        
        # Cache for future use
        self._cache_analysis(df, analysis_result)
        
        return analysis_result
    
    def _get_ai_insights_if_needed(self, data_classification: Dict[str, Any]) -> str:
        """
        Get AI insights only when truly needed
        
        Args:
            data_classification: Results from library-based classification
            
        Returns:
            AI insights or standard message
        """
        if not self.ai_client:
            return "Standard library-based analysis complete."
        
        # Determine if AI assistance is needed
        if self._should_use_ai(data_classification):
            try:
                # Create minimal prompt for AI
                data_summary = self._format_data_summary_for_ai(data_classification)
                ai_response = self.ai_client.analyze_data(data_summary)
                return ai_response
            except Exception as e:
                return f"AI analysis unavailable: {str(e)}. Using library-based analysis."
        else:
            return "Standard library-based analysis complete."
    
    def _should_use_ai(self, data_classification: Dict[str, Any]) -> bool:
        """
        Determine if AI assistance is needed based on data complexity
        
        Args:
            data_classification: Results from library-based classification
            
        Returns:
            True if AI assistance is recommended
        """
        # Check data size
        data_shape = data_classification.get("shape", (0, 0))
        if data_shape[0] > 10000:  # Large datasets
            return True
        
        # Check column complexity
        column_types = data_classification.get("column_types", {})
        if len(column_types.get("numeric", [])) > 10:  # Many numeric columns
            return True
        
        # Check data quality issues
        quality_assessment = data_classification.get("quality_assessment", {})
        if quality_assessment.get("quality_score", 1.0) < 0.8:  # Poor data quality
            return True
        
        # Check for complex patterns
        pattern_match = data_classification.get("pattern_match", {})
        if pattern_match.get("match_score", 0) < 0.5:  # Unclear pattern match
            return True
        
        return False  # Use library for simple cases
    
    def _format_data_summary_for_ai(self, data_classification: Dict[str, Any]) -> str:
        """
        Format data summary for minimal AI prompt
        
        Args:
            data_classification: Results from library-based classification
            
        Returns:
            Concise data summary for AI
        """
        shape = data_classification.get("shape", (0, 0))
        column_types = data_classification.get("column_types", {})
        pattern_match = data_classification.get("pattern_match", {})
        quality_assessment = data_classification.get("quality_assessment", {})
        
        summary = f"""
Data: {shape[0]} rows, {shape[1]} columns
Types: {len(column_types.get('numeric', []))} numeric, {len(column_types.get('categorical', []))} categorical
Pattern: {pattern_match.get('best_match', 'unknown')} (score: {pattern_match.get('match_score', 0):.2f})
Quality: {quality_assessment.get('quality_score', 1.0):.2f}
        """.strip()
        
        return summary
    
    def get_data_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate comprehensive data summary using library analysis
        
        Args:
            df: DataFrame to summarize
            
        Returns:
            Dictionary with data summary
        """
        return self.data_classifier.classify_data(df)
    
    def identify_data_patterns(self, df: pd.DataFrame, filename: str = None) -> Dict[str, Any]:
        """
        Identify data patterns using library-based pattern matching
        
        Args:
            df: DataFrame to analyze
            filename: Optional filename for pattern hints
            
        Returns:
            Dictionary with pattern identification results
        """
        data_classification = self.data_classifier.classify_data(df, filename)
        return data_classification.get("pattern_match", {})
    
    def suggest_visualizations(self, df: pd.DataFrame, filename: str = None) -> List[Dict[str, Any]]:
        """
        Suggest visualizations based on library analysis
        
        Args:
            df: DataFrame to analyze
            filename: Optional filename for context
            
        Returns:
            List of visualization suggestions
        """
        data_classification = self.data_classifier.classify_data(df, filename)
        return data_classification.get("visualization_suggestions", [])
    
    def get_template_recommendation(self, df: pd.DataFrame, filename: str = None) -> str:
        """
        Get recommended template based on data analysis
        
        Args:
            df: DataFrame to analyze
            filename: Optional filename for context
            
        Returns:
            Recommended template name
        """
        pattern_match = self.identify_data_patterns(df, filename)
        best_match = pattern_match.get("best_match")
        
        if best_match:
            return best_match
        else:
            # Default to standard template
            return "standard_dashboard"
    
    def _cache_analysis(self, df: pd.DataFrame, analysis_result: Dict[str, Any]) -> None:
        """
        Cache analysis results for future use
        
        Args:
            df: DataFrame that was analyzed
            analysis_result: Results to cache
        """
        # Create a simple hash of the DataFrame
        df_hash = hash(str(df.shape) + str(df.columns.tolist()) + str(df.dtypes.tolist()))
        self.analysis_cache[df_hash] = analysis_result
        
        # Limit cache size
        if len(self.analysis_cache) > 100:
            # Remove oldest entries
            oldest_key = next(iter(self.analysis_cache))
            del self.analysis_cache[oldest_key]
    
    def get_cached_analysis(self, df: pd.DataFrame) -> Optional[Dict[str, Any]]:
        """
        Get cached analysis if available
        
        Args:
            df: DataFrame to check cache for
            
        Returns:
            Cached analysis or None
        """
        df_hash = hash(str(df.shape) + str(df.columns.tolist()) + str(df.dtypes.tolist()))
        return self.analysis_cache.get(df_hash)
    
    def analyze_with_context(self, df: pd.DataFrame, filename: str = None, 
                           user_context: str = None) -> Dict[str, Any]:
        """
        Analyze dataset with additional user context
        
        Args:
            df: DataFrame to analyze
            filename: Optional filename
            user_context: Optional user-provided context
            
        Returns:
            Enhanced analysis results
        """
        # Get standard analysis
        analysis_result = self.analyze_dataset(df, filename)
        
        # Add user context if provided
        if user_context:
            analysis_result["user_context"] = user_context
            
            # Use AI for context-specific insights if needed
            if self.ai_client and self._should_use_ai(analysis_result["data_classification"]):
                try:
                    context_insights = self.ai_client.analyze_data(
                        self._format_data_summary_for_ai(analysis_result["data_classification"]),
                        additional_context=user_context
                    )
                    analysis_result["context_insights"] = context_insights
                except Exception as e:
                    analysis_result["context_insights"] = f"Context analysis unavailable: {str(e)}"
        
        return analysis_result
    
    def _detect_confounders_with_ai(self, data_classification: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Detect potential confounder columns using AI
        Works across any domain (optical, electrical, mechanical, etc.)
        
        Args:
            data_classification: Results from library-based classification
            
        Returns:
            List of confounder dictionaries with column, priority, and reason
        """
        if not self.ai_client:
            return []
        
        try:
            # Extract column types from classification
            column_types = data_classification.get('column_types', {})
            statistical_summary = data_classification.get('statistical_summary', {})
            domain = data_classification.get('pattern_match', {}).get('best_match', 'unknown')
            
            if not column_types:
                return []
            
            # Create concise column summary
            col_info = []
            
            # Add numeric columns
            for col in column_types.get('numeric', [])[:10]:
                col_info.append(f"{col}: numeric")
            
            # Add categorical columns with cardinality
            categorical_stats = statistical_summary.get('categorical_stats', {})
            for col in column_types.get('categorical', [])[:10]:
                unique_count = categorical_stats.get(col, {}).get('unique_count', 'N/A')
                col_info.append(f"{col}: categorical ({unique_count} values)")
            
            # Add datetime columns
            for col in column_types.get('datetime', [])[:5]:
                col_info.append(f"{col}: datetime")
            
            # Create AI prompt for confounder detection
            prompt = f"""Domain: {domain}
Columns:
{chr(10).join(col_info)}

Task: Identify potential CONFOUNDER columns (variables that might obscure data relationships).

Common confounders:
- Time/date/batch identifiers
- Environmental conditions (temperature, humidity, pressure)
- Test conditions (mode, setting, scenario, configuration)
- Device/equipment identifiers (model, serial, version)
- Location markers (site, station, position)

RESPOND WITH ONLY JSON (top 5 by importance):
{{"confounders": [{{"column": "exact_column_name", "priority": "high|medium|low", "reason": "brief explanation"}}]}}

Example:
{{"confounders": [{{"column": "temperature", "priority": "high", "reason": "Environmental variable"}}, {{"column": "batch_id", "priority": "medium", "reason": "Batch effects"}}]}}
"""
            
            # Call AI with minimal tokens
            response = self.ai_client.generate_response(
                prompt,
                context="You are a data analysis expert. Identify confounding variables.",
                options={"temperature": 0.2, "max_tokens": 200}
            )
            
            # Parse JSON response
            import json
            import re
            
            # Extract JSON from response
            response = response.strip()
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                data = json.loads(json_str)
                confounders = data.get('confounders', [])
                
                # Validate column names exist
                valid_confounders = []
                all_columns = (column_types.get('numeric', []) + 
                              column_types.get('categorical', []) + 
                              column_types.get('datetime', []))
                
                for conf in confounders:
                    if conf['column'] in all_columns:
                        valid_confounders.append(conf)
                    else:
                        print(f"[WARNING] AI suggested confounder '{conf['column']}' not found in data")
                
                print(f"[INFO] Detected {len(valid_confounders)} confounders: {[c['column'] for c in valid_confounders]}")
                return valid_confounders
            else:
                print("[WARNING] Could not parse AI confounder response")
                return []
                
        except Exception as e:
            print(f"[WARNING] Confounder detection failed: {e}, continuing without confounders")
            return []

