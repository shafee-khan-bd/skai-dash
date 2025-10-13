"""
Data Classification Library
Rule-based data analysis and classification for efficient visualization suggestions
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime


class DataClassifier:
    """Rule-based data classification system for visualization suggestions"""
    
    def __init__(self):
        self.optical_engineering_patterns = self._initialize_optical_patterns()
        self.data_type_thresholds = self._initialize_thresholds()
    
    def _initialize_optical_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize patterns specific to optical engineering data"""
        return {
            "spectrum_analyzer": {
                "required_columns": ["frequency", "power"],
                "optional_columns": ["phase", "snr", "harmonic", "frequency_hz", "frequency_ghz", "power_dbm", "noise_floor"],
                "suggested_plots": ["line", "scatter"],
                "template": "spectrum_analyzer",
                "description": "Frequency domain analysis data"
            },
            "oscilloscope": {
                "required_columns": ["time", "voltage", "channel"],
                "optional_columns": ["rms", "peak", "frequency", "time_s", "time_ns", "voltage_v", "pulse_amplitude"],
                "suggested_plots": ["line", "scatter"],
                "template": "oscilloscope",
                "description": "Time domain signal analysis data"
            },
            "optical_measurements": {
                "required_columns": ["device_type", "power", "wavelength"],
                "optional_columns": ["temperature", "bias", "gain", "efficiency", "wavelength_nm", "insertion_loss", "return_loss", "polarization_dependent_loss"],
                "suggested_plots": ["box", "violin", "scatter", "bar", "line"],
                "template": "optical_measurements",
                "description": "Optical device characterization data"
            },
            "electrical_circuits": {
                "required_columns": ["circuit_type", "frequency", "s21"],
                "optional_columns": ["noise_figure", "power", "temperature"],
                "suggested_plots": ["scatter", "line", "box"],
                "template": "electrical_circuits",
                "description": "RF circuit measurement data"
            },
            "test_results": {
                "required_columns": ["test_id", "component_type", "pass_fail"],
                "optional_columns": ["test_date", "operator", "station"],
                "suggested_plots": ["bar", "pie", "box"],
                "template": "test_results",
                "description": "Component test and quality control data"
            },
            "engineering_metrics": {
                "required_columns": ["date", "units_produced", "yield_rate"],
                "optional_columns": ["cost", "revenue", "satisfaction"],
                "suggested_plots": ["line", "area", "bar"],
                "template": "engineering_metrics",
                "description": "Production and business metrics data"
            },
            "laser_characterization": {
                "required_columns": ["current", "power"],
                "optional_columns": ["current_ma", "optical_power_mw", "wavelength_nm", "efficiency", "threshold_current"],
                "suggested_plots": ["line", "scatter"],
                "template": "laser_characterization",
                "description": "Laser characterization and performance data"
            },
            "fiber_optic_test": {
                "required_columns": ["distance", "loss"],
                "optional_columns": ["distance_km", "total_loss_db", "connector_loss", "splice_loss", "backscatter_power"],
                "suggested_plots": ["line", "scatter"],
                "template": "fiber_optic_test",
                "description": "Fiber optic test and OTDR data"
            },
            "optical_network": {
                "required_columns": ["timestamp", "channel_power"],
                "optional_columns": ["timestamp", "average_channel_power_dbm", "osnr", "ber", "utilization"],
                "suggested_plots": ["line", "heatmap", "scatter"],
                "template": "optical_network",
                "description": "Optical network monitoring and performance data"
            }
        }
    
    def _initialize_thresholds(self) -> Dict[str, Any]:
        """Initialize thresholds for data classification"""
        return {
            "large_dataset": 10000,
            "many_numeric_cols": 10,
            "many_categorical_cols": 15,
            "high_cardinality": 100,
            "missing_data_threshold": 0.1
        }
    
    def classify_data(self, df: pd.DataFrame, filename: str = None) -> Dict[str, Any]:
        """
        Comprehensive data classification using rule-based analysis
        
        Args:
            df: DataFrame to classify
            filename: Optional filename for pattern matching
            
        Returns:
            Dictionary with comprehensive data classification
        """
        # Basic data information
        data_info = {
            "shape": df.shape,
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.to_dict(),
            "filename": filename
        }
        
        # Column type classification
        column_types = self._classify_columns(df)
        data_info["column_types"] = column_types
        
        # Statistical analysis
        statistical_summary = self._get_statistical_summary(df, column_types)
        data_info["statistical_summary"] = statistical_summary
        
        # Pattern matching
        pattern_match = self._match_optical_patterns(df, column_types, filename)
        data_info["pattern_match"] = pattern_match
        
        # Data quality assessment
        quality_assessment = self._assess_data_quality(df)
        data_info["quality_assessment"] = quality_assessment
        
        # Visualization suggestions
        viz_suggestions = self._suggest_visualizations(column_types, pattern_match)
        data_info["visualization_suggestions"] = viz_suggestions
        
        return data_info
    
    def _classify_columns(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Classify columns by data type and characteristics"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        datetime_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
        boolean_cols = df.select_dtypes(include=['bool']).columns.tolist()
        
        # Further classify numeric columns
        continuous_cols = []
        discrete_cols = []
        
        for col in numeric_cols:
            unique_ratio = df[col].nunique() / len(df)
            if unique_ratio > 0.95:  # Likely continuous
                continuous_cols.append(col)
            else:  # Likely discrete
                discrete_cols.append(col)
        
        # Classify categorical columns by cardinality
        low_cardinality_cats = []
        high_cardinality_cats = []
        
        for col in categorical_cols:
            unique_count = df[col].nunique()
            if unique_count <= 20:
                low_cardinality_cats.append(col)
            else:
                high_cardinality_cats.append(col)
        
        return {
            "numeric": numeric_cols,
            "categorical": categorical_cols,
            "datetime": datetime_cols,
            "boolean": boolean_cols,
            "continuous": continuous_cols,
            "discrete": discrete_cols,
            "low_cardinality_categorical": low_cardinality_cats,
            "high_cardinality_categorical": high_cardinality_cats
        }
    
    def _get_statistical_summary(self, df: pd.DataFrame, column_types: Dict[str, List[str]]) -> Dict[str, Any]:
        """Generate statistical summary for data classification"""
        summary = {}
        
        # Basic statistics for numeric columns
        if column_types["numeric"]:
            numeric_summary = df[column_types["numeric"]].describe()
            summary["numeric_stats"] = numeric_summary.to_dict()
        
        # Categorical statistics
        if column_types["categorical"]:
            cat_stats = {}
            for col in column_types["categorical"]:
                cat_stats[col] = {
                    "unique_count": df[col].nunique(),
                    "most_common": df[col].value_counts().head(3).to_dict(),
                    "null_count": df[col].isnull().sum()
                }
            summary["categorical_stats"] = cat_stats
        
        # Missing data analysis
        missing_data = df.isnull().sum()
        summary["missing_data"] = {
            "total_missing": missing_data.sum(),
            "columns_with_missing": missing_data[missing_data > 0].to_dict(),
            "missing_percentage": (missing_data.sum() / (df.shape[0] * df.shape[1])) * 100
        }
        
        return summary
    
    def _match_optical_patterns(self, df: pd.DataFrame, column_types: Dict[str, List[str]], filename: str = None) -> Dict[str, Any]:
        """Match data against optical engineering patterns"""
        best_match = None
        match_score = 0
        
        # Check filename for pattern hints
        filename_hints = []
        if filename:
            filename_lower = filename.lower()
            for pattern_name in self.optical_engineering_patterns:
                if pattern_name.replace("_", " ") in filename_lower:
                    filename_hints.append(pattern_name)
        
        # Score each pattern
        for pattern_name, pattern_info in self.optical_engineering_patterns.items():
            score = self._calculate_pattern_score(df, column_types, pattern_info)
            
            # Boost score if filename matches
            if pattern_name in filename_hints:
                score *= 1.5
            
            if score > match_score:
                match_score = score
                best_match = pattern_name
        
        return {
            "best_match": best_match,
            "match_score": match_score,
            "pattern_info": self.optical_engineering_patterns.get(best_match, {}),
            "filename_hints": filename_hints
        }
    
    def _calculate_pattern_score(self, df: pd.DataFrame, column_types: Dict[str, List[str]], pattern_info: Dict[str, Any]) -> float:
        """Calculate how well the data matches a specific pattern"""
        score = 0.0
        required_cols = pattern_info.get("required_columns", [])
        optional_cols = pattern_info.get("optional_columns", [])
        
        # Check required columns
        required_matches = 0
        for req_col in required_cols:
            if self._find_matching_column(df.columns, req_col):
                required_matches += 1
        
        if required_matches == len(required_cols):
            score += 1.0  # Full score for required columns
        else:
            score += required_matches / len(required_cols) * 0.8  # Partial score
        
        # Check optional columns
        optional_matches = 0
        for opt_col in optional_cols:
            if self._find_matching_column(df.columns, opt_col):
                optional_matches += 1
        
        if optional_cols:
            score += optional_matches / len(optional_cols) * 0.2  # Bonus for optional columns
        
        # Check data types match expectations
        if self._check_data_types_match(df, column_types, pattern_info):
            score += 0.1
        
        return score
    
    def _find_matching_column(self, columns: List[str], target: str) -> bool:
        """Find if any column matches the target (case-insensitive, partial match)"""
        target_lower = target.lower()
        for col in columns:
            if target_lower in col.lower() or col.lower() in target_lower:
                return True
        return False
    
    def _check_data_types_match(self, df: pd.DataFrame, column_types: Dict[str, List[str]], pattern_info: Dict[str, Any]) -> bool:
        """Check if data types match pattern expectations"""
        # This is a simplified check - can be enhanced based on specific patterns
        pattern_name = pattern_info.get("template", "")
        
        if "spectrum" in pattern_name:
            # Should have numeric frequency and power columns
            return len(column_types["numeric"]) >= 2
        elif "oscilloscope" in pattern_name:
            # Should have numeric time and voltage columns
            return len(column_types["numeric"]) >= 2
        elif "optical" in pattern_name:
            # Should have categorical device types and numeric measurements
            return len(column_types["categorical"]) >= 1 and len(column_types["numeric"]) >= 1
        
        return True  # Default to True if no specific requirements
    
    def _assess_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Assess data quality for visualization recommendations"""
        total_cells = df.shape[0] * df.shape[1]
        missing_cells = df.isnull().sum().sum()
        
        quality_score = 1.0 - (missing_cells / total_cells)
        
        # Check for outliers in numeric columns
        outlier_info = {}
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = ((df[col] < (Q1 - 1.5 * IQR)) | (df[col] > (Q3 + 1.5 * IQR))).sum()
            outlier_info[col] = {
                "count": outliers,
                "percentage": (outliers / len(df)) * 100
            }
        
        return {
            "quality_score": quality_score,
            "missing_data_percentage": (missing_cells / total_cells) * 100,
            "outlier_analysis": outlier_info,
            "recommendation": self._get_quality_recommendation(quality_score)
        }
    
    def _get_quality_recommendation(self, quality_score: float) -> str:
        """Get recommendation based on data quality"""
        if quality_score >= 0.95:
            return "Excellent data quality - ready for visualization"
        elif quality_score >= 0.85:
            return "Good data quality - minor cleaning may be beneficial"
        elif quality_score >= 0.70:
            return "Fair data quality - consider data cleaning before visualization"
        else:
            return "Poor data quality - significant cleaning required"
    
    def _suggest_visualizations(self, column_types: Dict[str, List[str]], pattern_match: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Suggest visualizations based on data classification"""
        suggestions = []
        
        # Get pattern-based suggestions
        pattern_info = pattern_match.get("pattern_info", {})
        if pattern_info:
            pattern_suggestions = pattern_info.get("suggested_plots", [])
            for plot_type in pattern_suggestions:
                suggestions.append({
                    "plot_type": plot_type,
                    "reason": f"Recommended for {pattern_match.get('best_match', 'this data type')}",
                    "priority": "high",
                    "source": "pattern_match"
                })
        
        # Add rule-based suggestions
        numeric_cols = column_types["numeric"]
        categorical_cols = column_types["categorical"]
        datetime_cols = column_types["datetime"]
        
        # Single numeric variable
        if len(numeric_cols) == 1 and len(categorical_cols) == 0:
            suggestions.extend([
                {"plot_type": "histogram", "reason": "Show distribution of single numeric variable", "priority": "high", "source": "rule_based"},
                {"plot_type": "box", "reason": "Show quartiles and outliers", "priority": "medium", "source": "rule_based"}
            ])
        
        # Two numeric variables
        elif len(numeric_cols) >= 2 and len(categorical_cols) == 0:
            suggestions.extend([
                {"plot_type": "scatter", "reason": "Show relationship between two numeric variables", "priority": "high", "source": "rule_based"},
                {"plot_type": "line", "reason": "Show trend or correlation", "priority": "medium", "source": "rule_based"}
            ])
        
        # Numeric and categorical
        elif len(numeric_cols) >= 1 and len(categorical_cols) >= 1:
            suggestions.extend([
                {"plot_type": "box", "reason": "Compare distributions across categories", "priority": "high", "source": "rule_based"},
                {"plot_type": "bar", "reason": "Show categorical comparisons", "priority": "medium", "source": "rule_based"}
            ])
        
        # Time series data
        if len(datetime_cols) >= 1 and len(numeric_cols) >= 1:
            suggestions.extend([
                {"plot_type": "line", "reason": "Show trends over time", "priority": "high", "source": "rule_based"},
                {"plot_type": "area", "reason": "Show cumulative changes over time", "priority": "medium", "source": "rule_based"}
            ])
        
        # Remove duplicates and sort by priority
        unique_suggestions = []
        seen_plots = set()
        
        # Add high priority first
        for suggestion in suggestions:
            if suggestion["plot_type"] not in seen_plots and suggestion["priority"] == "high":
                unique_suggestions.append(suggestion)
                seen_plots.add(suggestion["plot_type"])
        
        # Add medium priority
        for suggestion in suggestions:
            if suggestion["plot_type"] not in seen_plots and suggestion["priority"] == "medium":
                unique_suggestions.append(suggestion)
                seen_plots.add(suggestion["plot_type"])
        
        return unique_suggestions[:5]  # Return top 5 suggestions
