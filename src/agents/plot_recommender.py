#!/usr/bin/env python3
"""
AI Plot Recommendation Engine
Provides intelligent plot suggestions based on data characteristics
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))

import pandas as pd
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import hashlib

from core.ai_client import AIClient
from plot_library_manager import PlotLibraryManager
from smart_parameter_selector import SmartParameterSelector


@dataclass
class PlotRecommendation:
    """Data class for plot recommendations"""
    plot_type: str
    x_axis: Optional[str]
    y_axis: Optional[str]
    color_by: Optional[str]
    size_by: Optional[str]
    grouping: Optional[str]
    confidence: float
    reasoning: str
    plot_options: Dict[str, Any]


class AIPlotRecommender:
    """
    AI-powered plot recommendation engine with smart caching
    
    Design Philosophy:
    - Minimal AI token usage (~100 tokens per recommendation)
    - Smart caching to avoid redundant AI calls
    - Uses plot_library.json as reference for AI
    - Returns top 3 plot suggestions
    """
    
    def __init__(self, ai_client: Optional[AIClient] = None):
        self.ai_client = ai_client
        self.plot_manager = PlotLibraryManager()
        self.param_selector = SmartParameterSelector(self.plot_manager)
        self.recommendation_cache = {}
    
    def get_recommendations(
        self, 
        df: pd.DataFrame, 
        domain: str = None,
        user_context: str = None,
        top_n: int = 3
    ) -> List[PlotRecommendation]:
        """
        Get AI-powered plot recommendations
        
        Args:
            df: DataFrame to analyze
            domain: Detected data domain (e.g., "optical_measurements")
            user_context: Additional context from user
            top_n: Number of recommendations to return (default: 3)
        
        Returns:
            List of PlotRecommendation objects
        """
        # Generate cache key from data structure
        cache_key = self._generate_cache_key(df, domain, user_context)
        
        # Check cache first
        if cache_key in self.recommendation_cache:
            print("[DEBUG] Using cached recommendations")
            return self.recommendation_cache[cache_key][:top_n]
        
        # Get data summary for AI
        data_summary = self._create_data_summary(df, domain)
        
        # Get AI recommendation if available
        if self.ai_client:
            print(f"[INFO] AI client available, getting AI recommendations...")
            try:
                recommendations = self._get_ai_recommendations(df, data_summary, user_context, top_n)
                print(f"[INFO] Got {len(recommendations)} AI recommendations")
            except Exception as e:
                print(f"[ERROR] AI recommendations failed: {e}")
                print(f"[INFO] Falling back to rule-based recommendations")
                recommendations = self._get_rule_based_recommendations(df, domain, top_n)
        else:
            print(f"[WARNING] AI client not available, using rule-based recommendations")
            # Fallback to rule-based recommendations
            recommendations = self._get_rule_based_recommendations(df, domain, top_n)
        
        # Cache the recommendations
        self.recommendation_cache[cache_key] = recommendations
        
        return recommendations[:top_n]
    
    def _generate_cache_key(self, df: pd.DataFrame, domain: str, user_context: str) -> str:
        """Generate cache key from data structure"""
        # Use column names, types, and domain for cache key
        key_parts = [
            f"cols:{','.join(df.columns)}",
            f"types:{','.join(df.dtypes.astype(str))}",
            f"shape:{df.shape}",
            f"domain:{domain or 'none'}",
            f"context:{user_context or 'none'}"
        ]
        key_string = "|".join(key_parts)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _create_data_summary(self, df: pd.DataFrame, domain: str) -> Dict[str, Any]:
        """Create minimal data summary for AI (minimize tokens)"""
        summary = {
            "columns": {},
            "shape": list(df.shape),
            "domain": domain or "unknown"
        }
        
        for col in df.columns:
            col_info = {
                "type": str(df[col].dtype),
                "null_count": int(df[col].isnull().sum())
            }
            
            # Add range for numeric columns
            if pd.api.types.is_numeric_dtype(df[col]):
                col_info["range"] = [float(df[col].min()), float(df[col].max())]
                col_info["mean"] = float(df[col].mean())
            
            # Add unique values for categorical columns
            elif pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_categorical_dtype(df[col]):
                unique_vals = df[col].unique()
                if len(unique_vals) <= 10:
                    col_info["unique_values"] = [str(v) for v in unique_vals]
                else:
                    col_info["unique_count"] = len(unique_vals)
            
            summary["columns"][col] = col_info
        
        return summary
    
    def _get_ai_recommendations(
        self, 
        df: pd.DataFrame,
        data_summary: Dict[str, Any], 
        user_context: str,
        top_n: int
    ) -> List[PlotRecommendation]:
        """Get recommendations from AI"""
        try:
            print(f"[DEBUG] Getting AI recommendations for {df.shape[0]} rows x {df.shape[1]} cols")
            
            # Get available plot types from library
            available_plots = self.plot_manager.get_available_plots()
            print(f"[DEBUG] Available plots from library: {len(available_plots)} plots")
            
            # Build plot descriptions from JSON
            plot_descriptions = {}
            for plot_type in available_plots:
                config = self.plot_manager.get_plot_config(plot_type)
                if config:
                    plot_descriptions[plot_type] = {
                        "description": config.get("description", ""),
                        "best_for": config.get("best_for", []),
                        "parameters": list(config.get("parameter_mapping", {}).keys())
                    }
            
            print(f"[DEBUG] Built descriptions for {len(plot_descriptions)} plots")
            
            # Create concise prompt for AI
            prompt = self._create_recommendation_prompt(data_summary, plot_descriptions, user_context, top_n)
            print(f"[DEBUG] Prompt created, length: {len(prompt)} chars")
            
            # Call AI with minimal context
            print(f"[DEBUG] Calling AI client...")
            response = self.ai_client.generate_response(
                prompt,
                context="You are a data visualization expert. Provide concise plot recommendations.",
                options={"temperature": 0.3, "max_tokens": 400}
            )
            print(f"[DEBUG] AI response received, length: {len(response)} chars")
            
            # Parse AI response with validation
            print(f"[DEBUG] Parsing AI response...")
            recommendations = self._parse_ai_response(response, data_summary, df)
            print(f"[DEBUG] Parsed {len(recommendations)} recommendations")
            
            return recommendations
            
        except Exception as e:
            print(f"[ERROR] AI recommendation failed with exception: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            print(f"[INFO] Falling back to rule-based recommendations")
            return self._get_rule_based_recommendations_from_summary(data_summary, df, top_n)
    
    def _create_recommendation_prompt(
        self, 
        data_summary: Dict[str, Any],
        plot_descriptions: Dict[str, str],
        user_context: str,
        top_n: int
    ) -> str:
        """Create minimal, efficient prompt for AI"""
        # Build concise column description
        col_desc = []
        for col_name, col_info in data_summary["columns"].items():
            if "range" in col_info:
                col_desc.append(f"{col_name}: {col_info['type']} [{col_info['range'][0]:.2f} to {col_info['range'][1]:.2f}]")
            elif "unique_values" in col_info:
                col_desc.append(f"{col_name}: categorical ({len(col_info['unique_values'])} values)")
            else:
                col_desc.append(f"{col_name}: {col_info['type']}")
        
        # Build concise plot library info
        plot_lib_desc = []
        for plot_type, desc_info in list(plot_descriptions.items())[:15]:  # Limit to 15 to save tokens
            best_for = ', '.join(desc_info.get('best_for', [])[:3])
            plot_lib_desc.append(f"  {plot_type}: {best_for}")
        
        prompt = f"""Data: {data_summary['shape'][0]} rows, {data_summary['shape'][1]} columns
Domain: {data_summary['domain']}
Columns: {', '.join(col_desc[:10])}  

AVAILABLE PLOTS FROM LIBRARY:
{chr(10).join(plot_lib_desc)}

CRITICAL: Recommend top {top_n} plot types from the above library ONLY.

For each recommendation, provide:
- plot_type: MUST be from available plots above
- x_axis: column name from data
- y_axis: column name from data (if required)
- color_by: column name (optional)
- size_by: column name (optional, scatter only)
- reasoning: one sentence explaining why

RESPOND WITH ONLY JSON ARRAY (no other text):
[{{"plot_type": "scatter", "x_axis": "col1", "y_axis": "col2", "color_by": "col3", "reasoning": "..."}}]"""

        if user_context:
            prompt += f"\nUser context: {user_context}"
        
        return prompt
    
    def _parse_ai_response(
        self, 
        response: str, 
        data_summary: Dict[str, Any],
        df: pd.DataFrame
    ) -> List[PlotRecommendation]:
        """
        Parse and validate AI response into PlotRecommendation objects
        Uses SmartParameterSelector for validation and auto-correction
        """
        try:
            # Try to extract JSON from response
            response = response.strip()
            
            # Find JSON array in response
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                suggestions = json.loads(json_str)
            else:
                # Try parsing entire response as JSON
                suggestions = json.loads(response)
            
            recommendations = []
            for i, sug in enumerate(suggestions):
                plot_type = sug.get('plot_type', 'scatter')
                
                # Validate and fill params using SmartParameterSelector
                ai_suggestion = {
                    "x": sug.get('x_axis'),
                    "y": sug.get('y_axis'),
                    "color": sug.get('color_by'),
                    "size": sug.get('size_by')
                }
                
                # Get validated parameters
                validated_params = self.param_selector.get_defaults(
                    df, 
                    plot_type, 
                    ai_suggestion=ai_suggestion
                )
                
                rec = PlotRecommendation(
                    plot_type=plot_type,
                    x_axis=validated_params.get('x'),
                    y_axis=validated_params.get('y'),
                    color_by=validated_params.get('color'),
                    size_by=validated_params.get('size'),
                    grouping=validated_params.get('facet_col'),
                    confidence=0.9 - (i * 0.15),  # Decreasing confidence
                    reasoning=sug.get('reasoning', 'AI suggested visualization'),
                    plot_options=validated_params
                )
                recommendations.append(rec)
            
            return recommendations
            
        except Exception as e:
            print(f"[WARNING] Could not parse AI response: {e}")
            # Fallback to rule-based
            return self._get_rule_based_recommendations_from_summary(data_summary, df, 3)
    
    def _get_rule_based_recommendations(
        self, 
        df: pd.DataFrame, 
        domain: str,
        top_n: int = 3
    ) -> List[PlotRecommendation]:
        """Get recommendations using rule-based logic (no AI)"""
        data_summary = self._create_data_summary(df, domain)
        return self._get_rule_based_recommendations_from_summary(data_summary, df, top_n)
    
    def _get_rule_based_recommendations_from_summary(
        self,
        data_summary: Dict[str, Any],
        df: pd.DataFrame,
        top_n: int = 3
    ) -> List[PlotRecommendation]:
        """Generate rule-based recommendations from data summary"""
        recommendations = []
        columns = data_summary["columns"]
        
        # Identify column types
        numeric_cols = [col for col, info in columns.items() if 'range' in info]
        categorical_cols = [col for col, info in columns.items() if 'unique_values' in info or 'unique_count' in info]
        
        # Rule 1: Scatter plot for 2+ numeric columns
        if len(numeric_cols) >= 2:
            rec = PlotRecommendation(
                plot_type="scatter",
                x_axis=numeric_cols[0],
                y_axis=numeric_cols[1],
                color_by=categorical_cols[0] if categorical_cols else None,
                size_by=None,
                grouping=None,
                confidence=0.9,
                reasoning=f"Shows relationship between {numeric_cols[0]} and {numeric_cols[1]}",
                plot_options={}
            )
            recommendations.append(rec)
        
        # Rule 2: Line plot for sequential data
        if len(numeric_cols) >= 2:
            rec = PlotRecommendation(
                plot_type="line",
                x_axis=numeric_cols[0],
                y_axis=numeric_cols[1],
                color_by=categorical_cols[0] if categorical_cols else None,
                size_by=None,
                grouping=None,
                confidence=0.75,
                reasoning=f"Shows trend of {numeric_cols[1]} across {numeric_cols[0]}",
                plot_options={}
            )
            recommendations.append(rec)
        
        # Rule 3: Box plot for distribution analysis
        if len(numeric_cols) >= 1:
            rec = PlotRecommendation(
                plot_type="box",
                x_axis=categorical_cols[0] if categorical_cols else None,
                y_axis=numeric_cols[0],
                color_by=categorical_cols[1] if len(categorical_cols) > 1 else None,
                size_by=None,
                grouping=None,
                confidence=0.7,
                reasoning=f"Shows distribution of {numeric_cols[0]}" + (f" by {categorical_cols[0]}" if categorical_cols else ""),
                plot_options={}
            )
            recommendations.append(rec)
        
        # Rule 4: Bar plot for categorical analysis
        if len(categorical_cols) >= 1 and len(numeric_cols) >= 1:
            rec = PlotRecommendation(
                plot_type="bar",
                x_axis=categorical_cols[0],
                y_axis=numeric_cols[0],
                color_by=categorical_cols[1] if len(categorical_cols) > 1 else None,
                size_by=None,
                grouping=None,
                confidence=0.65,
                reasoning=f"Compares {numeric_cols[0]} across {categorical_cols[0]} categories",
                plot_options={}
            )
            recommendations.append(rec)
        
        # Rule 5: Histogram for single numeric column
        if len(numeric_cols) >= 1:
            rec = PlotRecommendation(
                plot_type="histogram",
                x_axis=numeric_cols[0],
                y_axis=None,
                color_by=categorical_cols[0] if categorical_cols else None,
                size_by=None,
                grouping=None,
                confidence=0.6,
                reasoning=f"Shows distribution of {numeric_cols[0]} values",
                plot_options={}
            )
            recommendations.append(rec)
        
        return recommendations[:top_n]
    
    def recommend_for_filtered_data(
        self,
        original_df: pd.DataFrame,
        filtered_df: pd.DataFrame,
        previous_recommendation: PlotRecommendation = None,
        top_n: int = 3
    ) -> Tuple[bool, List[PlotRecommendation]]:
        """
        Get recommendations for filtered data
        
        Returns:
            Tuple of (should_update, recommendations)
            - should_update: True if recommendation should change due to filtering
            - recommendations: New plot recommendations
        """
        # Check if filter significantly changed the data
        structure_changed = self._check_structure_change(original_df, filtered_df)
        
        if not structure_changed and previous_recommendation:
            # Structure unchanged, keep previous recommendation
            return (False, [previous_recommendation])
        
        # Get new recommendations for filtered data
        new_recommendations = self.get_recommendations(filtered_df, top_n=top_n)
        
        return (True, new_recommendations)
    
    def _check_structure_change(self, original_df: pd.DataFrame, filtered_df: pd.DataFrame) -> bool:
        """Check if filtering significantly changed data structure"""
        # Check if number of rows changed significantly
        row_change_pct = abs(len(filtered_df) - len(original_df)) / len(original_df)
        if row_change_pct < 0.1:
            return False  # Less than 10% change, keep recommendation
        
        # Check if statistical properties changed significantly
        numeric_cols = original_df.select_dtypes(include=['number']).columns
        for col in numeric_cols:
            if col in filtered_df.columns:
                orig_mean = original_df[col].mean()
                filt_mean = filtered_df[col].mean()
                if abs(filt_mean - orig_mean) / orig_mean > 0.3:
                    return True  # Mean changed by >30%
        
        return False
    
    def clear_cache(self):
        """Clear the recommendation cache"""
        self.recommendation_cache.clear()
        print("[INFO] Recommendation cache cleared")
    
    def get_recommendation_summary(self, recommendations: List[PlotRecommendation]) -> str:
        """Get a formatted summary of recommendations"""
        if not recommendations:
            return "No recommendations available"
        
        summary = "**AI Recommendations:**\n\n"
        for i, rec in enumerate(recommendations, 1):
            summary += f"{i}. **{rec.plot_type.title()}** (confidence: {rec.confidence:.0%})\n"
            summary += f"   - {rec.reasoning}\n"
            if rec.x_axis:
                summary += f"   - X: {rec.x_axis}"
            if rec.y_axis:
                summary += f", Y: {rec.y_axis}"
            if rec.color_by:
                summary += f", Color: {rec.color_by}"
            summary += "\n\n"
        
        return summary


# Standalone testing
if __name__ == "__main__":
    # Test the recommender
    import numpy as np
    
    # Create test data
    test_df = pd.DataFrame({
        'wavelength': np.linspace(400, 700, 100),
        'power': np.random.rand(100) * 10,
        'efficiency': np.random.rand(100),
        'device_type': np.random.choice(['A', 'B', 'C'], 100),
        'temperature': np.random.rand(100) * 50 + 20
    })
    
    # Test without AI
    recommender = AIPlotRecommender(ai_client=None)
    recommendations = recommender.get_recommendations(test_df, domain="optical_measurements")
    
    print("Rule-based Recommendations:")
    print(recommender.get_recommendation_summary(recommendations))
    
    # Test with AI (if available)
    try:
        from core.ai_client import AIClient
        ai_client = AIClient()
        recommender_ai = AIPlotRecommender(ai_client=ai_client)
        recommendations_ai = recommender_ai.get_recommendations(test_df, domain="optical_measurements")
        
        print("\nAI-powered Recommendations:")
        print(recommender_ai.get_recommendation_summary(recommendations_ai))
    except Exception as e:
        print(f"\nAI test skipped: {e}")

