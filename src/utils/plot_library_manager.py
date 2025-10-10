"""
Plot Library Manager
Handles interaction with the comprehensive Plotly library JSON
"""

import json
from typing import Dict, List, Any, Optional
from pathlib import Path


class PlotLibraryManager:
    """Manages the comprehensive Plotly visualization library"""
    
    def __init__(self, library_path: str = "src/utils/plot_library.json"):
        self.library_path = Path(library_path)
        self.library = self._load_library()
    
    def _load_library(self) -> Dict[str, Any]:
        """Load the plot library from JSON file"""
        try:
            with open(self.library_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Plot library not found at {self.library_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in plot library: {e}")
    
    def get_available_plots(self, library: str = "plotly") -> List[str]:
        """
        Get list of available plot types
        
        Args:
            library: Library name (plotly, seaborn, etc.)
            
        Returns:
            List of available plot types
        """
        if library not in self.library:
            return []
        
        if "express" in self.library[library]:
            # Filter out metadata
            plots = [k for k in self.library[library]["express"].keys() if k != "metadata"]
            return plots
        return []
    
    def get_metadata(self, library: str = "plotly") -> Optional[Dict[str, Any]]:
        """Get metadata section from library"""
        return self.library.get(library, {}).get("metadata")
    
    def get_categories(self, library: str = "plotly") -> Dict[str, Any]:
        """Get plot categories from metadata"""
        metadata = self.get_metadata(library)
        if metadata:
            return metadata.get("categories", {})
        return {}
    
    def get_plots_by_category(self, category: str, library: str = "plotly") -> List[str]:
        """Get list of plots in a specific category"""
        categories = self.get_categories(library)
        if category in categories:
            return categories[category].get("plots", [])
        return []
    
    def get_plot_config(self, plot_type: str, library: str = "plotly") -> Optional[Dict[str, Any]]:
        """
        Get full configuration for a plot type (new preferred method)
        
        Returns:
            Complete plot configuration including parameter_mapping, default_selection_rules, etc.
        """
        return self.get_plot_info(plot_type, library, "express")
    
    def get_plot_info(self, plot_type: str, library: str = "plotly", 
                     sublibrary: str = "express") -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific plot type
        
        Args:
            plot_type: Name of the plot type
            library: Library name (plotly, seaborn, etc.)
            sublibrary: Sublibrary name (express, graph_objects, etc.)
            
        Returns:
            Dictionary with plot information or None if not found
        """
        try:
            return self.library[library][sublibrary][plot_type]
        except KeyError:
            return None
    
    def get_plot_description(self, plot_type: str, library: str = "plotly", 
                           sublibrary: str = "express") -> str:
        """Get description of a plot type"""
        plot_info = self.get_plot_info(plot_type, library, sublibrary)
        return plot_info.get("description", "No description available") if plot_info else "Plot not found"
    
    def get_best_use_cases(self, plot_type: str, library: str = "plotly", 
                          sublibrary: str = "express") -> List[str]:
        """Get best use cases for a plot type"""
        plot_info = self.get_plot_info(plot_type, library, sublibrary)
        return plot_info.get("best_for", []) if plot_info else []
    
    def get_data_requirements(self, plot_type: str, library: str = "plotly", 
                            sublibrary: str = "express") -> Dict[str, Any]:
        """Get data requirements for a plot type"""
        plot_info = self.get_plot_info(plot_type, library, sublibrary)
        return plot_info.get("data_requirements", {}) if plot_info else {}
    
    def get_common_options(self, plot_type: str, library: str = "plotly", 
                          sublibrary: str = "express") -> Dict[str, Any]:
        """Get common options for a plot type"""
        plot_info = self.get_plot_info(plot_type, library, sublibrary)
        return plot_info.get("common_options", {}) if plot_info else {}
    
    def get_styling_options(self, plot_type: str, library: str = "plotly", 
                           sublibrary: str = "express") -> Dict[str, Any]:
        """Get styling options for a plot type"""
        plot_info = self.get_plot_info(plot_type, library, sublibrary)
        return plot_info.get("styling_options", {}) if plot_info else {}
    
    def suggest_plots_for_data(self, data_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Suggest appropriate plots based on data characteristics
        
        Args:
            data_info: Dictionary containing data information
            
        Returns:
            List of suggested plots with reasoning
        """
        suggestions = []
        data_types = data_info.get("column_types", {})
        numeric_cols = [col for col, dtype in data_types.items() if dtype in ["int64", "float64"]]
        categorical_cols = [col for col, dtype in data_types.items() if dtype in ["object", "category"]]
        datetime_cols = [col for col, dtype in data_types.items() if "datetime" in str(dtype)]
        
        # Single numeric variable
        if len(numeric_cols) == 1 and len(categorical_cols) == 0:
            for plot_type in ["histogram", "box", "violin"]:
                plot_info = self.get_plot_info(plot_type)
                if plot_info:
                    suggestions.append({
                        "plot_type": plot_type,
                        "reasoning": f"Good for showing distribution of {numeric_cols[0]}",
                        "description": plot_info["description"],
                        "best_for": plot_info["best_for"]
                    })
        
        # Two numeric variables
        elif len(numeric_cols) >= 2 and len(categorical_cols) == 0:
            for plot_type in ["scatter", "line", "density_heatmap"]:
                plot_info = self.get_plot_info(plot_type)
                if plot_info:
                    suggestions.append({
                        "plot_type": plot_type,
                        "reasoning": f"Good for exploring relationship between numeric variables",
                        "description": plot_info["description"],
                        "best_for": plot_info["best_for"]
                    })
        
        # Numeric and categorical
        elif len(numeric_cols) >= 1 and len(categorical_cols) >= 1:
            for plot_type in ["box", "violin", "bar"]:
                plot_info = self.get_plot_info(plot_type)
                if plot_info:
                    suggestions.append({
                        "plot_type": plot_type,
                        "reasoning": f"Good for comparing {numeric_cols[0]} across categories",
                        "description": plot_info["description"],
                        "best_for": plot_info["best_for"]
                    })
        
        # Time series data
        if len(datetime_cols) >= 1 and len(numeric_cols) >= 1:
            for plot_type in ["line", "area", "scatter"]:
                plot_info = self.get_plot_info(plot_type)
                if plot_info:
                    suggestions.append({
                        "plot_type": plot_type,
                        "reasoning": f"Good for showing trends over time",
                        "description": plot_info["description"],
                        "best_for": plot_info["best_for"]
                    })
        
        return suggestions[:5]  # Return top 5 suggestions
    
    def get_themes(self) -> Dict[str, str]:
        """Get available themes"""
        return self.library.get("common_styling", {}).get("themes", {})
    
    def get_color_scales(self, scale_type: str = "continuous") -> List[str]:
        """Get available color scales"""
        return self.library.get("common_styling", {}).get("color_scales", {}).get(scale_type, [])
    
    def get_use_case_suggestions(self, use_case: str) -> List[str]:
        """Get plot suggestions for a specific use case"""
        return self.library.get("suggestions", {}).get("use_cases", {}).get(use_case, [])
    
    def validate_plot_options(self, plot_type: str, options: Dict[str, Any], 
                            library: str = "plotly", sublibrary: str = "express") -> Dict[str, Any]:
        """
        Validate plot options against the library definition
        
        Args:
            plot_type: Name of the plot type
            options: Options to validate
            library: Library name
            sublibrary: Sublibrary name
            
        Returns:
            Dictionary with validation results
        """
        plot_info = self.get_plot_info(plot_type, library, sublibrary)
        if not plot_info:
            return {"valid": False, "error": "Plot type not found"}
        
        common_options = plot_info.get("common_options", {})
        styling_options = plot_info.get("styling_options", {})
        
        valid_options = {}
        invalid_options = {}
        
        for key, value in options.items():
            if key in common_options:
                # Validate against common options
                option_def = common_options[key]
                if self._validate_option_value(value, option_def):
                    valid_options[key] = value
                else:
                    invalid_options[key] = f"Invalid value for {key}"
            elif key in styling_options:
                valid_options[key] = value
            else:
                invalid_options[key] = f"Unknown option: {key}"
        
        return {
            "valid": len(invalid_options) == 0,
            "valid_options": valid_options,
            "invalid_options": invalid_options
        }
    
    def _validate_option_value(self, value: Any, option_def: Dict[str, Any]) -> bool:
        """Validate a single option value against its definition"""
        option_type = option_def.get("type")
        
        if option_type == "string":
            if "options" in option_def:
                return value in option_def["options"]
            return isinstance(value, str)
        elif option_type == "integer":
            return isinstance(value, int)
        elif option_type == "float":
            if "range" in option_def:
                min_val, max_val = option_def["range"]
                return isinstance(value, (int, float)) and min_val <= value <= max_val
            return isinstance(value, (int, float))
        elif option_type == "boolean":
            return isinstance(value, bool)
        elif option_type == "array":
            return isinstance(value, list)
        elif option_type == "dict":
            return isinstance(value, dict)
        elif option_type == "column_name":
            return isinstance(value, str) or value is None
        
        return True  # Default to valid if type not specified

