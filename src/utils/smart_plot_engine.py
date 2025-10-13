#!/usr/bin/env python3
"""
Smart Plot Engine
AI-powered intelligent plotting with automatic filtering and parameter selection
"""

import pandas as pd
import json
import re
from typing import Dict, List, Any, Optional, Tuple
from plot_library_manager import PlotLibraryManager
from smart_parameter_selector import SmartParameterSelector


class SmartPlotEngine:
    """
    Intelligent plot creation with AI-powered filtering and parameter selection
    
    Features:
    - Dynamic filter count (0-3) based on data complexity
    - AI-powered confounder-aware filtering
    - Reuses existing analysis for token efficiency
    - Smart sample size protection
    """
    
    def __init__(self, ai_client, param_selector: SmartParameterSelector, plot_library: PlotLibraryManager):
        self.ai_client = ai_client
        self.param_selector = param_selector
        self.plot_library = plot_library
    
    def generate_smart_plot_config(
        self,
        df: pd.DataFrame,
        plot_type: str,
        existing_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate smart plot configuration with intelligent filtering
        
        Args:
            df: DataFrame to plot
            plot_type: Type of plot to create
            existing_analysis: Analysis from initial data upload (REUSE!)
        
        Returns:
            {
                'filters': [...],
                'plot_params': {...},
                'filtered_df': DataFrame,
                'reasoning': str,
                'filter_count': int
            }
        """
        print(f"[INFO] Generating smart plot config for {plot_type}")
        
        # Extract from existing analysis (NO re-computation!)
        data_classification = existing_analysis.get('data_classification', {})
        confounders = existing_analysis.get('confounders', [])
        domain = data_classification.get('detected_domain', 'unknown')
        
        # Build column analysis from available data
        column_analysis = self._build_column_analysis(df, data_classification)
        
        print(f"[INFO] Using cached confounders: {[c['column'] for c in confounders]}")
        
        # Calculate filter policy (rule-based)
        filter_policy = self.calculate_filter_policy(df, plot_type, column_analysis, confounders)
        
        print(f"[INFO] Filter policy: {filter_policy['recommended_count']} filters recommended")
        print(f"[INFO] Reasons: {filter_policy['reasons']}")
        
        # Generate rule-based smart config (pure rules, no AI for filters)
        print(f"[INFO] Using pure rule-based smart plot (100% reliable)")
        smart_config = self._create_rule_based_config(df, plot_type, column_analysis, filter_policy)
        
        # Apply filters and validate sample size
        filtered_df = self.apply_smart_filters(df, smart_config['filters'])
        
        # Check sample size
        min_required = min(len(df) * 0.01, 100)
        if len(filtered_df) < min_required:
            print(f"[WARNING] Filtered data too small ({len(filtered_df)} < {min_required}), relaxing filters")
            smart_config = self._relax_filters(df, smart_config, min_required)
            filtered_df = self.apply_smart_filters(df, smart_config['filters'])
        
        print(f"[SUCCESS] Smart plot config: {len(smart_config['filters'])} filters, {len(filtered_df)} rows")
        
        smart_config['filtered_df'] = filtered_df
        smart_config['filter_count'] = len(smart_config['filters'])
        
        return smart_config
    
    def calculate_filter_policy(
        self,
        df: pd.DataFrame,
        plot_type: str,
        column_analysis: Dict[str, Any],
        confounders: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculate recommended filter count (0-3) based on complexity rules
        
        Implements user's detailed filter count policy
        """
        # Default: 2 filters
        recommended = 2
        reasons = []
        priority_columns = []
        
        # ═══════════════════════════════════════════
        # CHECK FOR REDUCTION (2 → 1 or 0)
        # ═══════════════════════════════════════════
        
        # Small/simple data
        if len(df) <= 2000:
            categorical_cols = [c for c, info in column_analysis.items() if info['type'] == 'categorical']
            all_low_card = all(column_analysis[c].get('unique_count', 999) <= 12 for c in categorical_cols)
            
            if all_low_card:
                recommended = 1
                reasons.append("Small dataset with low cardinality categories")
        
        # Low-noise numeric plot
        numeric_cols = [c for c, info in column_analysis.items() if info['type'] == 'numeric']
        if plot_type in ['scatter', 'line', 'histogram'] and len(numeric_cols) >= 2:
            if recommended == 2:  # Only reduce if not already reduced
                recommended = 1
                reasons.append("Simple numeric plot with minimal noise expected")
        
        # ═══════════════════════════════════════════
        # CHECK FOR ESCALATION (2 → 3)
        # ═══════════════════════════════════════════
        
        # High cardinality in categorical columns
        for col_name, col_info in column_analysis.items():
            if col_info['type'] == 'categorical':
                unique_count = col_info.get('unique_count', 0)
                
                if unique_count > 20:
                    recommended = 3
                    reasons.append(f"High cardinality on {col_name} ({unique_count} categories)")
                    break
                elif unique_count > 5:
                    # Potential for escalation if used as color_by
                    priority_columns.append(col_name)
        
        # Visual density estimation
        estimated_marks = self._estimate_mark_count(df, plot_type)
        if estimated_marks > 10000:
            recommended = 3
            reasons.append(f"High visual density ({estimated_marks:,} estimated marks)")
        
        # Strong confounders detected
        if confounders:
            high_priority_confounders = [c for c in confounders if c.get('priority') == 'high']
            if len(high_priority_confounders) >= 2:
                recommended = max(recommended, 2)
                reasons.append(f"Multiple high-priority confounders detected")
            
            # Add confounders to priority list
            for conf in confounders[:3]:  # Top 3
                priority_columns.insert(0, conf['column'])  # Front of list
        
        # Build priority column list
        if not priority_columns:
            # Default priorities
            categorical_cols = [c for c, info in column_analysis.items() if info['type'] == 'categorical']
            priority_columns = categorical_cols[:5]
        
        return {
            'recommended_count': recommended,
            'reasons': reasons if reasons else ["Standard complexity"],
            'priority_columns': priority_columns[:5],  # Top 5
            'confounders': confounders
        }
    
    def _estimate_mark_count(self, df: pd.DataFrame, plot_type: str) -> int:
        """Estimate number of visual marks that will be created"""
        base_count = len(df)
        
        # Adjust by plot type
        if plot_type in ['scatter', 'line']:
            return base_count  # One mark per row
        elif plot_type in ['bar', 'box', 'violin']:
            return base_count // 2  # Grouped marks
        elif plot_type == 'histogram':
            return min(base_count, 50)  # Bins
        else:
            return base_count
    
    def _get_ai_smart_config(
        self,
        df: pd.DataFrame,
        plot_type: str,
        column_analysis: Dict[str, Any],
        domain: str,
        confounders: List[Dict[str, Any]],
        filter_policy: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get smart configuration from AI"""
        
        # Create efficient prompt
        prompt = self._create_smart_prompt(
            df, plot_type, column_analysis, domain, confounders, filter_policy
        )
        
        print(f"[DEBUG] Smart plot prompt length: {len(prompt)} chars")
        
        # Call AI
        response = self.ai_client.generate_response(
            prompt,
            context="You are a data visualization expert. Provide smart filtering and plotting suggestions.",
            options={"temperature": 0.3, "max_tokens": 400}
        )
        
        print(f"[DEBUG] AI response length: {len(response)} chars")
        
        # Parse and validate
        smart_config = self._parse_and_validate_response(
            response, df, plot_type, column_analysis, filter_policy
        )
        
        return smart_config
    
    def _create_smart_prompt(
        self,
        df: pd.DataFrame,
        plot_type: str,
        column_analysis: Dict[str, Any],
        domain: str,
        confounders: List[Dict[str, Any]],
        filter_policy: Dict[str, Any]
    ) -> str:
        """Create efficient AI prompt with specific choices to prevent AI errors"""
        
        # Build detailed column info with ACTUAL VALUES for AI to choose from
        col_details = []
        for col, info in list(column_analysis.items())[:15]:
            if info['type'] == 'numeric':
                col_details.append(f"{col}: numeric [{info.get('min', 0):.1f} to {info.get('max', 0):.1f}]")
            elif info['type'] == 'categorical':
                # Show actual available values for AI to choose from
                unique_vals = df[col].unique().tolist()
                if len(unique_vals) <= 10:
                    # Show all values
                    col_details.append(f"{col}: categorical - VALUES: {unique_vals}")
                else:
                    # Show top 5 most common
                    top_vals = df[col].value_counts().head(5).index.tolist()
                    col_details.append(f"{col}: categorical ({len(unique_vals)} total) - TOP 5: {top_vals}")
        
        # Confounder list
        confounder_names = [c['column'] for c in confounders] if confounders else ["none"]
        
        prompt = f"""Dataset (analyzed):
Domain: {domain}
Rows: {len(df)}

COLUMNS WITH AVAILABLE VALUES:
{chr(10).join(col_details)}

Plot Type: {plot_type}
Confounders: {', '.join(confounder_names)}

Filter Policy: Use EXACTLY {filter_policy['recommended_count']} filters

CRITICAL RULES:
1. Filter type MUST be "range" OR "multiselect" (NO OTHER TYPES!)
2. For "range" filters: use numeric columns, provide min and max numbers
3. For "multiselect" filters: use categorical columns, pick from VALUES shown above
4. NO COMMENTS in JSON (// is not allowed in JSON)
5. NO placeholder values - use actual values from the data above
6. Filters array must have exactly {filter_policy['recommended_count']} items

EXAMPLE VALID JSON:
{{
  "filters": [
    {{"column": "batch_number", "type": "multiselect", "values": [1, 2, 3], "reasoning": "Focus on common batches"}},
    {{"column": "power", "type": "range", "min": 10.5, "max": 50.2, "reasoning": "Exclude outliers"}}
  ],
  "plot_params": {{
    "x": "wavelength",
    "y": "power",
    "color": "device_type",
    "reasoning": "Shows power vs wavelength by device"
  }}
}}

RESPOND WITH ONLY VALID JSON (no comments, no placeholder values):
"""
        
        return prompt
    
    def _parse_and_validate_response(
        self,
        response: str,
        df: pd.DataFrame,
        plot_type: str,
        column_analysis: Dict[str, Any],
        filter_policy: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Parse and validate AI response with robust error handling"""
        
        print(f"[DEBUG] Parsing AI response (first 300 chars):\n{response[:300]}")
        
        # Try to extract and parse JSON with multiple methods
        data = None
        
        # Method 1: Clean and parse
        try:
            response_clean = response.strip()
            start_idx = response_clean.find('{')
            end_idx = response_clean.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response_clean[start_idx:end_idx]
                
                # Clean common AI JSON issues
                # 1. Remove JSON comments (// ... )
                json_str = re.sub(r'//.*?(?=\n|$)', '', json_str)  # Remove // comments
                
                # 2. Remove problematic newlines in strings
                json_str = json_str.replace('\n', ' ')
                
                # 3. Remove trailing commas
                json_str = re.sub(r',\s*}', '}', json_str)  # In objects
                json_str = re.sub(r',\s*]', ']', json_str)  # In arrays
                
                # 4. Fix common AI mistakes
                json_str = json_str.replace('"exact"', '"multiselect"')  # AI invents "exact" type
                
                data = json.loads(json_str)
                print("[INFO] JSON parsed successfully after cleaning")
        except json.JSONDecodeError as e:
            print(f"[WARNING] JSON parse error after cleaning: {e}")
            print(f"[DEBUG] Attempted to parse: {json_str[:200] if 'json_str' in locals() else 'N/A'}...")
        
        # Method 2: Try markdown code block extraction
        if not data:
            try:
                pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
                match = re.search(pattern, response, re.DOTALL)
                if match:
                    json_str = match.group(1)
                    data = json.loads(json_str)
                    print("[INFO] JSON extracted from markdown")
            except:
                pass
        
        # Fallback: Use rule-based config
        if not data:
            print("[WARNING] All JSON parsing failed, using rule-based fallback")
            return self._create_fallback_config(df, plot_type, column_analysis, filter_policy)
        
        # Validate structure
        if 'filters' not in data or 'plot_params' not in data:
            print("[WARNING] Missing required fields, using fallback")
            return self._create_fallback_config(df, plot_type, column_analysis, filter_policy)
        
        # Validate filter count
        filters = data['filters']
        recommended = filter_policy['recommended_count']
        
        if len(filters) > recommended:
            print(f"[INFO] AI suggested {len(filters)} filters, trimming to {recommended}")
            filters = filters[:recommended]
        
        # Validate each filter
        validated_filters = []
        for f in filters:
            validated_filter = self._validate_filter(f, df, column_analysis)
            if validated_filter:
                validated_filters.append(validated_filter)
        
        # If no valid filters after validation, use rule-based config
        if recommended > 0 and len(validated_filters) == 0:
            print("[WARNING] No valid filters after validation, using rule-based config")
            return self._create_rule_based_config(df, plot_type, column_analysis, filter_policy)
        
        # Validate plot params (reuse SmartParameterSelector!)
        validated_params = self.param_selector.get_defaults(
            df, plot_type,
            ai_suggestion={
                'x': data['plot_params'].get('x'),
                'y': data['plot_params'].get('y'),
                'color': data['plot_params'].get('color')
            }
        )
        
        return {
            'filters': validated_filters,
            'plot_params': validated_params,
            'reasoning': data['plot_params'].get('reasoning', 'AI-suggested configuration')
        }
    
    def _validate_filter(
        self,
        filter_config: Dict[str, Any],
        df: pd.DataFrame,
        column_analysis: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Validate a single filter configuration"""
        
        column = filter_config.get('column')
        filter_type = filter_config.get('type')
        
        # Check column exists
        if column not in df.columns:
            print(f"[WARNING] Filter column '{column}' not found, skipping")
            return None
        
        col_info = column_analysis.get(column, {})
        
        # Validate range filter
        if filter_type == 'range':
            if col_info.get('type') != 'numeric':
                print(f"[WARNING] Range filter on non-numeric '{column}', skipping")
                return None
            
            # Clamp to actual data range
            actual_min = df[column].min()
            actual_max = df[column].max()
            
            return {
                'column': column,
                'type': 'range',
                'min': max(filter_config.get('min', actual_min), actual_min),
                'max': min(filter_config.get('max', actual_max), actual_max),
                'reasoning': filter_config.get('reasoning', '')
            }
        
        # Validate multiselect filter
        elif filter_type == 'multiselect':
            if col_info.get('type') not in ['categorical', 'object']:
                print(f"[WARNING] Multiselect filter on non-categorical '{column}', skipping")
                return None
            
            # Validate values exist
            valid_values = df[column].unique().tolist()
            suggested_values = filter_config.get('values', [])
            
            # Check for placeholder values (val1, val2, etc.)
            placeholder_patterns = ['val1', 'val2', 'val3', 'value1', 'value2', 'example']
            has_placeholders = any(
                str(v).lower() in placeholder_patterns for v in suggested_values
            )
            
            if has_placeholders:
                print(f"[WARNING] AI used placeholder values for '{column}', using top common values instead")
                # Use top 3 most common values as fallback
                top_vals = df[column].value_counts().head(3).index.tolist()
                valid_selected = top_vals
            else:
                # Keep only values that exist
                valid_selected = [v for v in suggested_values if v in valid_values]
            
            if not valid_selected:
                print(f"[WARNING] No valid values for filter '{column}', using fallback")
                # Fallback to top 3 most common
                valid_selected = df[column].value_counts().head(3).index.tolist()
            
            return {
                'column': column,
                'type': 'multiselect',
                'values': valid_selected,
                'reasoning': filter_config.get('reasoning', 'Filter applied')
            }
        
        else:
            print(f"[WARNING] Unknown filter type '{filter_type}', skipping")
            return None
    
    def apply_smart_filters(self, df: pd.DataFrame, filter_configs: List[Dict[str, Any]]) -> pd.DataFrame:
        """Apply filters to dataframe"""
        filtered_df = df.copy()
        
        for f in filter_configs:
            if f['type'] == 'range':
                filtered_df = filtered_df[
                    (filtered_df[f['column']] >= f['min']) &
                    (filtered_df[f['column']] <= f['max'])
                ]
                print(f"[INFO] Applied range filter on {f['column']}: [{f['min']:.2f}, {f['max']:.2f}]")
            
            elif f['type'] == 'multiselect':
                filtered_df = filtered_df[
                    filtered_df[f['column']].isin(f['values'])
                ]
                print(f"[INFO] Applied multiselect filter on {f['column']}: {f['values']}")
        
        return filtered_df
    
    def _relax_filters(
        self,
        df: pd.DataFrame,
        smart_config: Dict[str, Any],
        min_required: int
    ) -> Dict[str, Any]:
        """Relax filters to ensure minimum sample size"""
        
        filters = smart_config['filters'].copy()
        
        while len(filters) > 0:
            # Remove last filter
            removed = filters.pop()
            print(f"[INFO] Removing filter on {removed['column']} to preserve sample size")
            
            # Test new filtered size
            test_df = self.apply_smart_filters(df, filters)
            
            if len(test_df) >= min_required:
                break
        
        smart_config['filters'] = filters
        return smart_config
    
    def _create_smart_prompt(
        self,
        df: pd.DataFrame,
        plot_type: str,
        column_analysis: Dict[str, Any],
        domain: str,
        confounders: List[Dict[str, Any]],
        filter_policy: Dict[str, Any]
    ) -> str:
        """Create efficient AI prompt"""
        
        # Concise column summary (top 15 columns)
        col_summary = []
        for col, info in list(column_analysis.items())[:15]:
            if info['type'] == 'numeric':
                col_summary.append(f"{col}: numeric [{info.get('min', 0):.1f}-{info.get('max', 0):.1f}]")
            elif info['type'] == 'categorical':
                unique_count = info.get('unique_count', 'N/A')
                col_summary.append(f"{col}: categorical ({unique_count} values)")
            else:
                col_summary.append(f"{col}: {info['type']}")
        
        # Confounder names
        confounder_names = [c['column'] for c in confounders] if confounders else ["none"]
        
        # Priority columns
        priority_cols = filter_policy['priority_columns'][:5]
        
        prompt = f"""Dataset (analyzed):
Domain: {domain}
Rows: {len(df)}
Columns:
{chr(10).join(col_summary)}

Plot Type: {plot_type}

Confounders (already detected): {', '.join(confounder_names)}

Filter Policy:
- Use EXACTLY {filter_policy['recommended_count']} filters
- Priority columns: {', '.join(priority_cols)}
- Reason: {'; '.join(filter_policy['reasons'])}

Guidelines:
1. Filter confounders first to stabilize relationships
2. Reduce high-cardinality categories if present
3. Focus numeric ranges only if needed for clarity
4. Keep representative data distribution
5. DO NOT filter dependent variable (y-axis)

RESPOND WITH ONLY JSON:
{{
  "filters": [
    {{"column": "exact_col_name", "type": "range", "min": num, "max": num, "reasoning": "why"}},
    {{"column": "exact_col_name", "type": "multiselect", "values": ["val1", "val2"], "reasoning": "why"}}
  ],
  "plot_params": {{
    "x": "col_name",
    "y": "col_name",
    "color": "col_name_or_null",
    "reasoning": "why these params"
  }}
}}

CRITICAL: filters array MUST have exactly {filter_policy['recommended_count']} items.
"""
        
        return prompt
    
    def _build_column_analysis(self, df: pd.DataFrame, data_classification: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build column analysis dictionary from dataframe and classification results
        
        Creates structure needed for Smart Plot Engine from data_classifier output
        """
        column_analysis = {}
        
        column_types = data_classification.get('column_types', {})
        statistical_summary = data_classification.get('statistical_summary', {})
        
        # Process each column
        for col in df.columns:
            col_info = {'type': 'unknown', 'unique_count': df[col].nunique()}
            
            # Determine type
            if col in column_types.get('numeric', []):
                col_info['type'] = 'numeric'
                # Get min/max from stats
                numeric_stats = statistical_summary.get('numeric_stats', {})
                if col in numeric_stats:
                    col_info['min'] = numeric_stats[col].get('min', df[col].min())
                    col_info['max'] = numeric_stats[col].get('max', df[col].max())
                    col_info['mean'] = numeric_stats[col].get('mean', df[col].mean())
                else:
                    col_info['min'] = df[col].min()
                    col_info['max'] = df[col].max()
                    col_info['mean'] = df[col].mean()
            
            elif col in column_types.get('categorical', []):
                col_info['type'] = 'categorical'
                # Get unique count from categorical stats
                categorical_stats = statistical_summary.get('categorical_stats', {})
                if col in categorical_stats:
                    col_info['unique_count'] = categorical_stats[col].get('unique_count', df[col].nunique())
                else:
                    col_info['unique_count'] = df[col].nunique()
            
            elif col in column_types.get('datetime', []):
                col_info['type'] = 'datetime'
            
            elif col in column_types.get('boolean', []):
                col_info['type'] = 'categorical'  # Treat as categorical
                col_info['unique_count'] = 2
            
            column_analysis[col] = col_info
        
        return column_analysis
    
    def _create_rule_based_config(
        self,
        df: pd.DataFrame,
        plot_type: str,
        column_analysis: Dict[str, Any],
        filter_policy: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create intelligent rule-based smart plot configuration
        Uses SmartParameterSelector + confounder-based filtering
        """
        print("[INFO] Creating rule-based smart plot configuration")
        
        # Use SmartParameterSelector for params (no AI)
        plot_params = self.param_selector.get_defaults(df, plot_type, ai_suggestion=None)
        
        # Create simple filters based on confounders
        filters = []
        confounders = filter_policy.get('confounders', [])
        recommended_count = filter_policy.get('recommended_count', 0)
        
        for conf in confounders[:recommended_count]:
            col = conf['column']
            if col not in df.columns:
                continue
            
            col_info = column_analysis.get(col, {})
            
            # Create appropriate filter
            if col_info.get('type') == 'categorical':
                unique_vals = df[col].unique()
                if len(unique_vals) > 5:
                    # Take most common values
                    top_vals = df[col].value_counts().head(3).index.tolist()
                    filters.append({
                        'column': col,
                        'type': 'multiselect',
                        'values': top_vals,
                        'reasoning': f"Focus on top {len(top_vals)} most common values"
                    })
            
            elif col_info.get('type') == 'numeric':
                # Focus on middle 80% (exclude outliers)
                q10 = df[col].quantile(0.1)
                q90 = df[col].quantile(0.9)
                filters.append({
                    'column': col,
                    'type': 'range',
                    'min': q10,
                    'max': q90,
                    'reasoning': "Focus on central 80% of data"
                })
            
            if len(filters) >= recommended_count:
                break
        
        return {
            'filters': filters,
            'plot_params': plot_params,
            'reasoning': 'Rule-based configuration (AI parsing failed)'
        }


# Testing
if __name__ == "__main__":
    print("Smart Plot Engine module loaded")
    print("Use from main application")

