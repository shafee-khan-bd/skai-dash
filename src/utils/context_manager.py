#!/usr/bin/env python3
"""
Context Manager for SKAI-DASH
Handles context persistence and retrieval for AI conversations
"""

import json
import pickle
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path

class ContextManager:
    """Manages conversation context and data summaries"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.context_dir = Path("data/context")
        self.context_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_context = {}
        self.context_history = []
        
    def create_context_summary(self, 
                             data_info: Dict[str, Any], 
                             analysis_results: Dict[str, Any],
                             user_preferences: Dict[str, Any] = None) -> str:
        """Create a comprehensive context summary for AI"""
        
        context_parts = []
        
        # Data summary
        if data_info:
            context_parts.append("=== DATA CONTEXT ===")
            context_parts.append(f"Dataset: {data_info.get('filename', 'Unknown')}")
            context_parts.append(f"Shape: {data_info.get('shape', 'Unknown')}")
            context_parts.append(f"Columns: {', '.join(data_info.get('columns', []))}")
            
            if data_info.get('domain'):
                context_parts.append(f"Domain: {data_info['domain']}")
            
            if data_info.get('data_types'):
                context_parts.append(f"Data types: {data_info['data_types']}")
        
        # Analysis results
        if analysis_results:
            context_parts.append("\n=== ANALYSIS CONTEXT ===")
            context_parts.append(f"Domain detected: {analysis_results.get('domain', 'Unknown')}")
            context_parts.append(f"Quality score: {analysis_results.get('quality_score', 'Unknown')}")
            context_parts.append(f"Patterns found: {len(analysis_results.get('patterns', []))}")
            
            if analysis_results.get('recommended_visualizations'):
                context_parts.append(f"Recommended visualizations: {', '.join(analysis_results['recommended_visualizations'])}")
            
            if analysis_results.get('insights'):
                context_parts.append(f"Key insights: {analysis_results['insights']}")
        
        # User preferences
        if user_preferences:
            context_parts.append("\n=== USER PREFERENCES ===")
            for pref_type, pref_data in user_preferences.items():
                if isinstance(pref_data, dict) and 'preferred' in pref_data:
                    context_parts.append(f"{pref_type}: {pref_data['preferred']}")
        
        return "\n".join(context_parts)
    
    def save_context(self, context_data: Dict[str, Any], session_id: str = None):
        """Save context data for later retrieval"""
        if not session_id:
            session_id = "default"
        
        context_entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "context_data": context_data
        }
        
        self.context_history.append(context_entry)
        
        # Save to file
        context_file = self.context_dir / f"{session_id}_context.json"
        try:
            with open(context_file, 'w') as f:
                json.dump(self.context_history, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save context: {e}")
    
    def load_context(self, session_id: str = None) -> List[Dict[str, Any]]:
        """Load context history for a session"""
        if not session_id:
            session_id = "default"
        
        context_file = self.context_dir / f"{session_id}_context.json"
        
        if context_file.exists():
            try:
                with open(context_file, 'r') as f:
                    self.context_history = json.load(f)
                return self.context_history
            except Exception as e:
                print(f"Warning: Could not load context: {e}")
                return []
        else:
            return []
    
    def get_recent_context(self, hours: int = 24) -> str:
        """Get recent context summary"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_contexts = []
        
        for context_entry in self.context_history:
            context_time = datetime.fromisoformat(context_entry["timestamp"])
            if context_time > cutoff_time:
                recent_contexts.append(context_entry)
        
        if not recent_contexts:
            return "No recent context available."
        
        # Create summary from recent contexts
        summary_parts = []
        summary_parts.append(f"Recent activity ({len(recent_contexts)} entries):")
        
        for context in recent_contexts[-5:]:  # Last 5 entries
            timestamp = context["timestamp"]
            data_info = context["context_data"].get("data_info", {})
            summary_parts.append(f"- {timestamp}: {data_info.get('filename', 'Unknown file')}")
        
        return "\n".join(summary_parts)
    
    def create_ai_prompt_context(self, 
                                current_request: str,
                                data_info: Dict[str, Any] = None,
                                analysis_results: Dict[str, Any] = None,
                                user_preferences: Dict[str, Any] = None) -> str:
        """Create optimized context for AI prompts"""
        
        context_parts = []
        
        # Add recent context if available
        recent_context = self.get_recent_context(hours=2)
        if recent_context and recent_context != "No recent context available.":
            context_parts.append("=== RECENT CONTEXT ===")
            context_parts.append(recent_context)
        
        # Add current data context
        if data_info:
            context_parts.append("\n=== CURRENT DATA ===")
            context_parts.append(f"File: {data_info.get('filename', 'Unknown')}")
            context_parts.append(f"Shape: {data_info.get('shape', 'Unknown')}")
            context_parts.append(f"Domain: {data_info.get('domain', 'Unknown')}")
        
        # Add analysis context
        if analysis_results:
            context_parts.append("\n=== ANALYSIS RESULTS ===")
            context_parts.append(f"Domain: {analysis_results.get('domain', 'Unknown')}")
            context_parts.append(f"Quality: {analysis_results.get('quality_score', 'Unknown')}")
        
        # Add user preferences
        if user_preferences:
            context_parts.append("\n=== USER PREFERENCES ===")
            for pref_type, pref_data in user_preferences.items():
                if isinstance(pref_data, dict) and 'preferred' in pref_data:
                    context_parts.append(f"{pref_type}: {pref_data['preferred']}")
        
        # Add current request
        context_parts.append(f"\n=== CURRENT REQUEST ===")
        context_parts.append(current_request)
        
        return "\n".join(context_parts)
    
    def update_context_with_feedback(self, 
                                   feedback: str, 
                                   effectiveness_score: float,
                                   session_id: str = None):
        """Update context with user feedback for learning"""
        if not session_id:
            session_id = "default"
        
        feedback_entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "feedback": feedback,
            "effectiveness_score": effectiveness_score
        }
        
        # Add to context history
        self.context_history.append(feedback_entry)
        
        # Save updated context
        self.save_context({}, session_id)
    
    def get_context_for_visualization(self, 
                                    data_info: Dict[str, Any],
                                    plot_type: str) -> str:
        """Get context specifically for visualization requests"""
        
        context_parts = []
        context_parts.append("=== VISUALIZATION CONTEXT ===")
        context_parts.append(f"Dataset: {data_info.get('filename', 'Unknown')}")
        context_parts.append(f"Shape: {data_info.get('shape', 'Unknown')}")
        context_parts.append(f"Domain: {data_info.get('domain', 'Unknown')}")
        context_parts.append(f"Requested plot: {plot_type}")
        
        # Add column information
        if data_info.get('columns'):
            context_parts.append(f"Available columns: {', '.join(data_info['columns'])}")
        
        # Add data type information
        if data_info.get('data_types'):
            context_parts.append(f"Data types: {data_info['data_types']}")
        
        return "\n".join(context_parts)
    
    def get_context_for_dashboard(self, 
                                data_info: Dict[str, Any],
                                user_requirements: str) -> str:
        """Get context specifically for dashboard generation"""
        
        context_parts = []
        context_parts.append("=== DASHBOARD CONTEXT ===")
        context_parts.append(f"Dataset: {data_info.get('filename', 'Unknown')}")
        context_parts.append(f"Shape: {data_info.get('shape', 'Unknown')}")
        context_parts.append(f"Domain: {data_info.get('domain', 'Unknown')}")
        context_parts.append(f"User requirements: {user_requirements}")
        
        # Add column information for widget generation
        if data_info.get('columns'):
            context_parts.append(f"Columns for filtering: {', '.join(data_info['columns'])}")
        
        # Add recent dashboard preferences
        recent_context = self.get_recent_context(hours=24)
        if "dashboard" in recent_context.lower():
            context_parts.append(f"\n=== RECENT DASHBOARD CONTEXT ===")
            context_parts.append(recent_context)
        
        return "\n".join(context_parts)
