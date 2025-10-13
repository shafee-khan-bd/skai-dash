#!/usr/bin/env python3
"""
Session Manager for SKAI-DASH
Handles context persistence, user preferences, and learning
"""

import json
import os
import pickle
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
import pandas as pd

class SessionManager:
    """Manages user sessions, context persistence, and preference learning"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.session_dir = Path("data/sessions")
        self.preferences_dir = Path("data/preferences")
        self.context_dir = Path("data/context")
        
        # Create directories if they don't exist
        self._create_directories()
        
        # Session state
        self.current_session_id = None
        self.current_session = {}
        self.user_preferences = {}
        self.context_history = []
        
    def _create_directories(self):
        """Create necessary directories for session management"""
        for directory in [self.session_dir, self.preferences_dir, self.context_dir]:
            directory.mkdir(parents=True, exist_ok=True)
    
    def start_session(self, user_id: str = "default", session_type: str = "analysis") -> str:
        """Start a new session and return session ID"""
        session_id = self._generate_session_id(user_id, session_type)
        self.current_session_id = session_id
        
        # Initialize session data
        self.current_session = {
            "session_id": session_id,
            "user_id": user_id,
            "session_type": session_type,
            "start_time": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "data_files": [],
            "analyses": [],
            "visualizations": [],
            "dashboards": [],
            "chat_history": [],
            "user_actions": [],
            "preferences_learned": []
        }
        
        # Load user preferences
        self._load_user_preferences(user_id)
        
        # Save session
        self._save_session()
        
        return session_id
    
    def _generate_session_id(self, user_id: str, session_type: str) -> str:
        """Generate unique session ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        content = f"{user_id}_{session_type}_{timestamp}"
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def update_session(self, **kwargs):
        """Update current session with new data"""
        if not self.current_session_id:
            raise ValueError("No active session. Call start_session() first.")
        
        self.current_session.update(kwargs)
        self.current_session["last_activity"] = datetime.now().isoformat()
        self._save_session()
    
    def add_data_file(self, file_path: str, file_info: Dict[str, Any]):
        """Add data file information to session"""
        file_entry = {
            "file_path": file_path,
            "upload_time": datetime.now().isoformat(),
            "file_info": file_info,
            "analysis_count": 0,
            "visualization_count": 0
        }
        
        self.current_session["data_files"].append(file_entry)
        self.update_session()
    
    def add_analysis(self, analysis_data: Dict[str, Any]):
        """Add analysis to session history"""
        analysis_entry = {
            "timestamp": datetime.now().isoformat(),
            "analysis_data": analysis_data,
            "user_feedback": None,
            "effectiveness_score": None
        }
        
        self.current_session["analyses"].append(analysis_entry)
        self.update_session()
        
        # Learn from analysis patterns
        self._learn_from_analysis(analysis_data)
    
    def add_visualization(self, viz_data: Dict[str, Any]):
        """Add visualization to session history"""
        viz_entry = {
            "timestamp": datetime.now().isoformat(),
            "visualization_data": viz_data,
            "user_interaction_count": 0,
            "export_count": 0
        }
        
        self.current_session["visualizations"].append(viz_entry)
        self.update_session()
        
        # Learn from visualization preferences
        self._learn_from_visualization(viz_data)
    
    def add_dashboard(self, dashboard_data: Dict[str, Any]):
        """Add dashboard to session history"""
        dashboard_entry = {
            "timestamp": datetime.now().isoformat(),
            "dashboard_data": dashboard_data,
            "user_modifications": 0,
            "export_count": 0,
            "code_preview_count": 0
        }
        
        self.current_session["dashboards"].append(dashboard_entry)
        self.update_session()
        
        # Learn from dashboard preferences
        self._learn_from_dashboard(dashboard_data)
    
    def add_chat_message(self, message: str, response: str, message_type: str = "user"):
        """Add chat message to session history"""
        chat_entry = {
            "timestamp": datetime.now().isoformat(),
            "message_type": message_type,
            "message": message,
            "response": response if message_type == "ai" else None,
            "context_used": None
        }
        
        self.current_session["chat_history"].append(chat_entry)
        self.update_session()
    
    def add_user_action(self, action_type: str, action_data: Dict[str, Any]):
        """Track user actions for learning"""
        action_entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": action_type,
            "action_data": action_data,
            "session_context": self._get_current_context()
        }
        
        self.current_session["user_actions"].append(action_entry)
        self.update_session()
        
        # Learn from user actions
        self._learn_from_action(action_type, action_data)
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get summary of current session"""
        if not self.current_session_id:
            return {}
        
        return {
            "session_id": self.current_session_id,
            "duration": self._calculate_session_duration(),
            "data_files_count": len(self.current_session["data_files"]),
            "analyses_count": len(self.current_session["analyses"]),
            "visualizations_count": len(self.current_session["visualizations"]),
            "dashboards_count": len(self.current_session["dashboards"]),
            "chat_messages_count": len(self.current_session["chat_history"]),
            "user_actions_count": len(self.current_session["user_actions"]),
            "preferences_learned": len(self.current_session["preferences_learned"])
        }
    
    def get_user_preferences(self) -> Dict[str, Any]:
        """Get learned user preferences"""
        return self.user_preferences
    
    def get_context_summary(self) -> str:
        """Generate context summary for AI"""
        if not self.current_session_id:
            return "No active session."
        
        summary_parts = []
        
        # Session overview
        summary_parts.append(f"Session: {self.current_session_id}")
        summary_parts.append(f"Duration: {self._calculate_session_duration()}")
        
        # Data files
        if self.current_session["data_files"]:
            files_summary = []
            for file_info in self.current_session["data_files"]:
                files_summary.append(f"- {file_info['file_info'].get('filename', 'Unknown')} ({file_info['file_info'].get('shape', 'Unknown shape')})")
            summary_parts.append(f"Data files: {len(self.current_session['data_files'])}")
            summary_parts.extend(files_summary)
        
        # Recent analyses
        recent_analyses = self.current_session["analyses"][-3:]  # Last 3 analyses
        if recent_analyses:
            summary_parts.append(f"Recent analyses: {len(recent_analyses)}")
            for analysis in recent_analyses:
                analysis_type = analysis["analysis_data"].get("domain", "Unknown")
                summary_parts.append(f"- {analysis_type} analysis")
        
        # User preferences
        if self.user_preferences:
            summary_parts.append("Learned preferences:")
            for pref_type, pref_data in self.user_preferences.items():
                if isinstance(pref_data, dict) and "preferred" in pref_data:
                    summary_parts.append(f"- {pref_type}: {pref_data['preferred']}")
        
        return "\n".join(summary_parts)
    
    def _calculate_session_duration(self) -> str:
        """Calculate session duration"""
        if not self.current_session_id:
            return "0 minutes"
        
        start_time = datetime.fromisoformat(self.current_session["start_time"])
        duration = datetime.now() - start_time
        
        hours, remainder = divmod(duration.total_seconds(), 3600)
        minutes, _ = divmod(remainder, 60)
        
        if hours > 0:
            return f"{int(hours)}h {int(minutes)}m"
        else:
            return f"{int(minutes)}m"
    
    def _get_current_context(self) -> Dict[str, Any]:
        """Get current session context"""
        return {
            "session_id": self.current_session_id,
            "data_files": len(self.current_session.get("data_files", [])),
            "analyses": len(self.current_session.get("analyses", [])),
            "visualizations": len(self.current_session.get("visualizations", [])),
            "dashboards": len(self.current_session.get("dashboards", []))
        }
    
    def _learn_from_analysis(self, analysis_data: Dict[str, Any]):
        """Learn from analysis patterns"""
        domain = analysis_data.get("domain", "unknown")
        visualization_types = analysis_data.get("recommended_visualizations", [])
        
        if domain not in self.user_preferences:
            self.user_preferences[domain] = {
                "analysis_count": 0,
                "preferred_visualizations": {},
                "common_patterns": []
            }
        
        self.user_preferences[domain]["analysis_count"] += 1
        
        # Track visualization preferences
        for viz_type in visualization_types:
            if viz_type not in self.user_preferences[domain]["preferred_visualizations"]:
                self.user_preferences[domain]["preferred_visualizations"][viz_type] = 0
            self.user_preferences[domain]["preferred_visualizations"][viz_type] += 1
        
        self._save_user_preferences()
    
    def _learn_from_visualization(self, viz_data: Dict[str, Any]):
        """Learn from visualization preferences"""
        viz_type = viz_data.get("type", "unknown")
        domain = viz_data.get("domain", "unknown")
        
        if f"{domain}_visualizations" not in self.user_preferences:
            self.user_preferences[f"{domain}_visualizations"] = {}
        
        if viz_type not in self.user_preferences[f"{domain}_visualizations"]:
            self.user_preferences[f"{domain}_visualizations"][viz_type] = 0
        
        self.user_preferences[f"{domain}_visualizations"][viz_type] += 1
        
        self._save_user_preferences()
    
    def _learn_from_dashboard(self, dashboard_data: Dict[str, Any]):
        """Learn from dashboard preferences"""
        template_type = dashboard_data.get("template_type", "unknown")
        domain = dashboard_data.get("domain", "unknown")
        
        if f"{domain}_dashboards" not in self.user_preferences:
            self.user_preferences[f"{domain}_dashboards"] = {}
        
        if template_type not in self.user_preferences[f"{domain}_dashboards"]:
            self.user_preferences[f"{domain}_dashboards"][template_type] = 0
        
        self.user_preferences[f"{domain}_dashboards"][template_type] += 1
        
        self._save_user_preferences()
    
    def _learn_from_action(self, action_type: str, action_data: Dict[str, Any]):
        """Learn from user actions"""
        if "user_actions" not in self.user_preferences:
            self.user_preferences["user_actions"] = {}
        
        if action_type not in self.user_preferences["user_actions"]:
            self.user_preferences["user_actions"][action_type] = 0
        
        self.user_preferences["user_actions"][action_type] += 1
        
        # Learn specific preferences
        if action_type == "export_dashboard":
            format_type = action_data.get("format", "python")
            if "preferred_export_format" not in self.user_preferences:
                self.user_preferences["preferred_export_format"] = {}
            if format_type not in self.user_preferences["preferred_export_format"]:
                self.user_preferences["preferred_export_format"][format_type] = 0
            self.user_preferences["preferred_export_format"][format_type] += 1
        
        self._save_user_preferences()
    
    def _load_user_preferences(self, user_id: str):
        """Load user preferences from file"""
        prefs_file = self.preferences_dir / f"{user_id}_preferences.json"
        
        if prefs_file.exists():
            try:
                with open(prefs_file, 'r') as f:
                    self.user_preferences = json.load(f)
            except Exception as e:
                print(f"Warning: Could not load user preferences: {e}")
                self.user_preferences = {}
        else:
            self.user_preferences = {}
    
    def _save_user_preferences(self):
        """Save user preferences to file"""
        if not self.current_session_id:
            return
        
        user_id = self.current_session.get("user_id", "default")
        prefs_file = self.preferences_dir / f"{user_id}_preferences.json"
        
        try:
            with open(prefs_file, 'w') as f:
                json.dump(self.user_preferences, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save user preferences: {e}")
    
    def _save_session(self):
        """Save current session to file"""
        if not self.current_session_id:
            return
        
        session_file = self.session_dir / f"{self.current_session_id}.json"
        
        try:
            with open(session_file, 'w') as f:
                json.dump(self.current_session, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save session: {e}")