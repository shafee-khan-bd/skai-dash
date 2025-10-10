#!/usr/bin/env python3
"""
Smart Parameter Selector
Automatically selects optimal plot parameters using JSON rules + optional AI enhancement
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from plot_library_manager import PlotLibraryManager


class SmartParameterSelector:
    """
    Intelligently selects plot parameters using:
    1. JSON default_selection_rules (always available)
    2. AI suggestions (optional enhancement)
    3. Fallback heuristics (safety net)
    """
    
    def __init__(self, plot_library_manager: PlotLibraryManager):
        self.plot_library = plot_library_manager
    
    def get_defaults(
        self,
        df: pd.DataFrame,
        plot_type: str,
        ai_suggestion: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get default parameters for a plot type
        
        Args:
            df: DataFrame to analyze
            plot_type: Type of plot (e.g., "scatter", "heatmap")
            ai_suggestion: Optional AI-suggested parameters
        
        Returns:
            Dictionary of parameter names to column names/values
        """
        # Get plot configuration from JSON
        plot_config = self.plot_library.get_plot_config(plot_type)
        
        if not plot_config:
            print(f"[WARNING] No config for plot type: {plot_type}")
            return {}
        
        # Analyze dataframe columns
        col_analysis = self._analyze_columns(df)
        
        # Get JSON default rules
        default_rules = plot_config.get("default_selection_rules", {})
        
        # Apply rules to get defaults
        defaults = {}
        for param, rule in default_rules.items():
            defaults[param] = self._apply_rule(rule, col_analysis)
        
        # Merge with AI suggestion (AI overrides rules)
        if ai_suggestion:
            defaults = self._merge_ai_suggestion(defaults, ai_suggestion, col_analysis)
        
        # Validate against requirements
        validated = self._validate_params(defaults, plot_config, col_analysis)
        
        return validated
    
    def _analyze_columns(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Categorize dataframe columns by type"""
        analysis = {
            "numeric": df.select_dtypes(include=[np.number]).columns.tolist(),
            "categorical": df.select_dtypes(include=['object', 'category']).columns.tolist(),
            "datetime": df.select_dtypes(include=['datetime']).columns.tolist(),
            "all": df.columns.tolist()
        }
        
        # Add counts for easy reference
        analysis["numeric_count"] = len(analysis["numeric"])
        analysis["categorical_count"] = len(analysis["categorical"])
        analysis["datetime_count"] = len(analysis["datetime"])
        
        return analysis
    
    def _apply_rule(self, rule: Dict[str, List[str]], col_analysis: Dict) -> Optional[str]:
        """
        Apply a selection rule to find appropriate column
        
        Rule format: {"priority": ["first_numeric", "first_categorical", "none"]}
        """
        if not isinstance(rule, dict) or "priority" not in rule:
            return None
        
        for priority_rule in rule["priority"]:
            result = self._execute_priority_rule(priority_rule, col_analysis)
            if result is not None:
                return result
        
        return None
    
    def _execute_priority_rule(self, rule: str, col_analysis: Dict) -> Optional[str]:
        """Execute a single priority rule"""
        
        # Numeric column rules
        if rule == "first_numeric":
            return col_analysis["numeric"][0] if col_analysis["numeric"] else None
        elif rule == "second_numeric":
            return col_analysis["numeric"][1] if len(col_analysis["numeric"]) >= 2 else None
        elif rule == "third_numeric":
            return col_analysis["numeric"][2] if len(col_analysis["numeric"]) >= 3 else None
        elif rule == "all_numeric_columns":
            return col_analysis["numeric"] if col_analysis["numeric"] else None
        
        # Categorical column rules
        elif rule == "first_categorical":
            return col_analysis["categorical"][0] if col_analysis["categorical"] else None
        elif rule == "second_categorical":
            return col_analysis["categorical"][1] if len(col_analysis["categorical"]) >= 2 else None
        elif rule == "all_categorical_columns":
            return col_analysis["categorical"] if col_analysis["categorical"] else None
        
        # Datetime column rules
        elif rule == "first_datetime":
            return col_analysis["datetime"][0] if col_analysis["datetime"] else None
        
        # General column rules
        elif rule == "first_column":
            return col_analysis["all"][0] if col_analysis["all"] else None
        elif rule == "second_column":
            return col_analysis["all"][1] if len(col_analysis["all"]) >= 2 else None
        
        # Special rules
        elif rule == "none":
            return None
        
        else:
            print(f"[WARNING] Unknown priority rule: {rule}")
            return None
    
    def _merge_ai_suggestion(
        self, 
        defaults: Dict[str, Any], 
        ai_suggestion: Dict[str, Any],
        col_analysis: Dict
    ) -> Dict[str, Any]:
        """
        Merge AI suggestions with defaults
        AI suggestions take priority but are validated
        """
        merged = defaults.copy()
        
        for param, ai_value in ai_suggestion.items():
            if ai_value is None or ai_value == "none" or ai_value == "None":
                merged[param] = None
                continue
            
            # Validate AI suggestion
            if isinstance(ai_value, str) and ai_value in col_analysis["all"]:
                # Valid column name
                merged[param] = ai_value
            elif isinstance(ai_value, list):
                # For multi-column params (e.g., dimensions)
                valid_cols = [c for c in ai_value if c in col_analysis["all"]]
                merged[param] = valid_cols if valid_cols else defaults.get(param)
            else:
                # AI suggested invalid column, keep default
                print(f"[INFO] AI suggested invalid {param}: {ai_value}, using default")
                # Keep defaults[param]
        
        return merged
    
    def _validate_params(
        self,
        params: Dict[str, Any],
        plot_config: Dict,
        col_analysis: Dict
    ) -> Dict[str, Any]:
        """
        Validate parameters against plot requirements
        Auto-correct or fill missing required params
        """
        validated = {}
        param_mapping = plot_config.get("parameter_mapping", {})
        
        for param, requirements in param_mapping.items():
            value = params.get(param)
            is_required = requirements.get("required", False)
            allowed_types = requirements.get("types", ["any"])
            
            # Required param missing?
            if is_required and not value:
                # Try to find a suitable column
                value = self._find_suitable_column(allowed_types, col_analysis)
                if value:
                    print(f"[INFO] Auto-filled required param {param}: {value}")
            
            # Validate type if value exists
            if value and isinstance(value, str) and value in col_analysis["all"]:
                # Type check (if specific types required)
                if not self._column_matches_types(value, allowed_types, col_analysis):
                    print(f"[WARNING] Column {value} type mismatch for {param}")
                    # Try to find alternative
                    alt = self._find_suitable_column(allowed_types, col_analysis)
                    if alt:
                        value = alt
                        print(f"[INFO] Auto-corrected {param} to: {value}")
            
            validated[param] = value
        
        return validated
    
    def _find_suitable_column(self, allowed_types: List[str], col_analysis: Dict) -> Optional[str]:
        """Find a suitable column matching allowed types"""
        for allowed_type in allowed_types:
            if allowed_type == "numeric" and col_analysis["numeric"]:
                return col_analysis["numeric"][0]
            elif allowed_type == "categorical" and col_analysis["categorical"]:
                return col_analysis["categorical"][0]
            elif allowed_type == "datetime" and col_analysis["datetime"]:
                return col_analysis["datetime"][0]
            elif allowed_type == "any" and col_analysis["all"]:
                return col_analysis["all"][0]
        
        return None
    
    def _column_matches_types(self, column: str, allowed_types: List[str], col_analysis: Dict) -> bool:
        """Check if column type matches allowed types"""
        if "any" in allowed_types:
            return True
        
        if "numeric" in allowed_types and column in col_analysis["numeric"]:
            return True
        if "categorical" in allowed_types and column in col_analysis["categorical"]:
            return True
        if "datetime" in allowed_types and column in col_analysis["datetime"]:
            return True
        
        return False


# Testing
if __name__ == "__main__":
    # Create test dataframe
    test_df = pd.DataFrame({
        'wavelength': np.linspace(400, 700, 100),
        'power': np.random.rand(100) * 10,
        'efficiency': np.random.rand(100),
        'device_type': np.random.choice(['A', 'B', 'C'], 100),
        'temperature': np.random.rand(100) * 50 + 20
    })
    
    # Test parameter selector
    plot_mgr = PlotLibraryManager()
    selector = SmartParameterSelector(plot_mgr)
    
    # Test scatter defaults
    print("Testing scatter plot defaults:")
    defaults = selector.get_defaults(test_df, "scatter")
    print(f"Defaults: {defaults}")
    
    # Test with AI suggestion
    print("\nTesting with AI suggestion:")
    ai_sug = {"x": "wavelength", "y": "power", "color": "temperature"}
    defaults_ai = selector.get_defaults(test_df, "scatter", ai_suggestion=ai_sug)
    print(f"AI-enhanced: {defaults_ai}")
    
    print("\n✅ Smart Parameter Selector working!")

