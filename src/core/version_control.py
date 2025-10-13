#!/usr/bin/env python3
"""
Version Control System for SKAI-DASH
Handles dashboard versions, change tracking, and rollback capabilities
"""

import json
import os
import hashlib
import shutil
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import pandas as pd

class VersionControl:
    """Version control system for dashboards and configurations"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.versions_dir = Path("data/versions")
        self.versions_dir.mkdir(parents=True, exist_ok=True)
        
        # Version metadata
        self.current_version = None
        self.version_history = []
        
    def create_version(self, 
                      dashboard_code: str,
                      metadata: Dict[str, Any],
                      user_id: str = "default",
                      description: str = "") -> str:
        """Create a new version of a dashboard"""
        
        # Generate version ID
        version_id = self._generate_version_id(dashboard_code, metadata)
        
        # Create version directory
        version_dir = self.versions_dir / version_id
        version_dir.mkdir(parents=True, exist_ok=True)
        
        # Save dashboard code
        code_file = version_dir / "dashboard.py"
        with open(code_file, 'w', encoding='utf-8') as f:
            f.write(dashboard_code)
        
        # Save metadata
        version_metadata = {
            'version_id': version_id,
            'created_at': datetime.now().isoformat(),
            'user_id': user_id,
            'description': description,
            'metadata': metadata,
            'code_hash': self._calculate_code_hash(dashboard_code),
            'code_size': len(dashboard_code)
        }
        
        metadata_file = version_dir / "metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(version_metadata, f, indent=2)
        
        # Update version history
        self._update_version_history(version_metadata)
        
        return version_id
    
    def get_version(self, version_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific version"""
        version_dir = self.versions_dir / version_id
        
        if not version_dir.exists():
            return None
        
        try:
            # Load metadata
            metadata_file = version_dir / "metadata.json"
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            # Load dashboard code
            code_file = version_dir / "dashboard.py"
            with open(code_file, 'r', encoding='utf-8') as f:
                dashboard_code = f.read()
            
            return {
                'version_id': version_id,
                'metadata': metadata,
                'dashboard_code': dashboard_code
            }
        except Exception as e:
            print(f"Error loading version {version_id}: {e}")
            return None
    
    def list_versions(self, limit: int = 20) -> List[Dict[str, Any]]:
        """List available versions"""
        versions = []
        
        # Load version history
        history_file = self.versions_dir / "history.json"
        if history_file.exists():
            with open(history_file, 'r', encoding='utf-8') as f:
                version_history = json.load(f)
            
            # Return limited results
            for version_info in version_history[:limit]:
                version_dir = self.versions_dir / version_info['version_id']
                if version_dir.exists():
                    versions.append(version_info)
        
        return versions
    
    def compare_versions(self, version1_id: str, version2_id: str) -> Dict[str, Any]:
        """Compare two versions"""
        version1 = self.get_version(version1_id)
        version2 = self.get_version(version2_id)
        
        if not version1 or not version2:
            return {'error': 'One or both versions not found'}
        
        # Compare code
        code1 = version1['dashboard_code']
        code2 = version2['dashboard_code']
        
        differences = self._calculate_differences(code1, code2)
        
        # Compare metadata
        metadata1 = version1['metadata']['metadata']
        metadata2 = version2['metadata']['metadata']
        
        metadata_diff = self._compare_metadata(metadata1, metadata2)
        
        return {
            'version1': version1_id,
            'version2': version2_id,
            'code_differences': differences,
            'metadata_differences': metadata_diff,
            'comparison_time': datetime.now().isoformat()
        }
    
    def rollback_to_version(self, version_id: str) -> Dict[str, Any]:
        """Rollback to a specific version"""
        version = self.get_version(version_id)
        
        if not version:
            return {'error': 'Version not found'}
        
        # Update current version
        self.current_version = version_id
        
        return {
            'success': True,
            'version_id': version_id,
            'rolled_back_at': datetime.now().isoformat(),
            'dashboard_code': version['dashboard_code'],
            'metadata': version['metadata']
        }
    
    def create_branch(self, base_version_id: str, branch_name: str, user_id: str = "default") -> str:
        """Create a new branch from an existing version"""
        base_version = self.get_version(base_version_id)
        
        if not base_version:
            raise ValueError(f"Base version {base_version_id} not found")
        
        # Create new version with branch information
        branch_metadata = base_version['metadata']['metadata'].copy()
        branch_metadata['branch'] = branch_name
        branch_metadata['base_version'] = base_version_id
        
        branch_version_id = self.create_version(
            base_version['dashboard_code'],
            branch_metadata,
            user_id,
            f"Branch '{branch_name}' created from {base_version_id}"
        )
        
        return branch_version_id
    
    def merge_branch(self, branch_version_id: str, target_version_id: str, user_id: str = "default") -> Dict[str, Any]:
        """Merge a branch back to target version"""
        branch_version = self.get_version(branch_version_id)
        target_version = self.get_version(target_version_id)
        
        if not branch_version or not target_version:
            return {'error': 'One or both versions not found'}
        
        # For now, simple merge (in a real system, this would be more sophisticated)
        merged_code = self._merge_code(target_version['dashboard_code'], branch_version['dashboard_code'])
        
        # Create merged version
        merged_metadata = target_version['metadata']['metadata'].copy()
        merged_metadata['merged_from'] = branch_version_id
        merged_metadata['merge_time'] = datetime.now().isoformat()
        
        merged_version_id = self.create_version(
            merged_code,
            merged_metadata,
            user_id,
            f"Merged branch {branch_version_id} into {target_version_id}"
        )
        
        return {
            'success': True,
            'merged_version_id': merged_version_id,
            'merged_at': datetime.now().isoformat()
        }
    
    def export_version(self, version_id: str, export_path: str) -> bool:
        """Export a version to external file"""
        version = self.get_version(version_id)
        
        if not version:
            return False
        
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                f.write(version['dashboard_code'])
            return True
        except Exception as e:
            print(f"Error exporting version: {e}")
            return False
    
    def _generate_version_id(self, code: str, metadata: Dict[str, Any]) -> str:
        """Generate unique version ID"""
        content = f"{code}{json.dumps(metadata, sort_keys=True)}"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        hash_part = hashlib.md5(content.encode()).hexdigest()[:8]
        return f"v{timestamp}_{hash_part}"
    
    def _calculate_code_hash(self, code: str) -> str:
        """Calculate hash of dashboard code"""
        return hashlib.sha256(code.encode()).hexdigest()
    
    def _update_version_history(self, version_metadata: Dict[str, Any]):
        """Update version history file"""
        history_file = self.versions_dir / "history.json"
        
        if history_file.exists():
            with open(history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
        else:
            history = []
        
        # Add new version to beginning
        history.insert(0, version_metadata)
        
        # Keep only last 100 versions
        history = history[:100]
        
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2)
    
    def _calculate_differences(self, code1: str, code2: str) -> Dict[str, Any]:
        """Calculate differences between two code versions"""
        lines1 = code1.splitlines()
        lines2 = code2.splitlines()
        
        # Simple line-by-line comparison
        differences = []
        max_lines = max(len(lines1), len(lines2))
        
        for i in range(max_lines):
            line1 = lines1[i] if i < len(lines1) else ""
            line2 = lines2[i] if i < len(lines2) else ""
            
            if line1 != line2:
                differences.append({
                    'line_number': i + 1,
                    'version1': line1,
                    'version2': line2,
                    'change_type': 'modified' if line1 and line2 else ('deleted' if line1 else 'added')
                })
        
        return {
            'total_differences': len(differences),
            'differences': differences[:20],  # Limit to first 20 differences
            'lines_added': sum(1 for d in differences if d['change_type'] == 'added'),
            'lines_deleted': sum(1 for d in differences if d['change_type'] == 'deleted'),
            'lines_modified': sum(1 for d in differences if d['change_type'] == 'modified')
        }
    
    def _compare_metadata(self, metadata1: Dict[str, Any], metadata2: Dict[str, Any]) -> Dict[str, Any]:
        """Compare metadata between versions"""
        differences = {}
        
        # Get all keys from both metadata
        all_keys = set(metadata1.keys()) | set(metadata2.keys())
        
        for key in all_keys:
            val1 = metadata1.get(key)
            val2 = metadata2.get(key)
            
            if val1 != val2:
                differences[key] = {
                    'version1': val1,
                    'version2': val2
                }
        
        return differences
    
    def _merge_code(self, code1: str, code2: str) -> str:
        """Simple code merging (in a real system, this would use proper merge algorithms)"""
        # For now, just return the newer code (code2)
        # In a real implementation, this would use diff/merge algorithms
        return code2
    
    def cleanup_old_versions(self, days_old: int = 30):
        """Clean up old versions to save space"""
        cutoff_date = datetime.now() - timedelta(days=days_old)
        cleaned_count = 0
        
        for version_dir in self.versions_dir.iterdir():
            if version_dir.is_dir() and version_dir.name != "history.json":
                metadata_file = version_dir / "metadata.json"
                if metadata_file.exists():
                    try:
                        with open(metadata_file, 'r', encoding='utf-8') as f:
                            metadata = json.load(f)
                        
                        created_at = datetime.fromisoformat(metadata['created_at'])
                        if created_at < cutoff_date:
                            shutil.rmtree(version_dir)
                            cleaned_count += 1
                    except Exception:
                        # Skip corrupted metadata
                        continue
        
        return cleaned_count


class CollaborationManager:
    """Manages real-time collaboration features"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.collaborators = {}
        self.active_sessions = {}
        
    def add_collaborator(self, user_id: str, session_id: str, permissions: Dict[str, bool]):
        """Add a collaborator to a session"""
        if session_id not in self.active_sessions:
            self.active_sessions[session_id] = {
                'owner': user_id,
                'collaborators': {},
                'created_at': datetime.now().isoformat()
            }
        
        self.active_sessions[session_id]['collaborators'][user_id] = {
            'permissions': permissions,
            'joined_at': datetime.now().isoformat(),
            'last_activity': datetime.now().isoformat()
        }
        
        return True
    
    def remove_collaborator(self, user_id: str, session_id: str):
        """Remove a collaborator from a session"""
        if session_id in self.active_sessions:
            if user_id in self.active_sessions[session_id]['collaborators']:
                del self.active_sessions[session_id]['collaborators'][user_id]
                return True
        return False
    
    def update_collaborator_activity(self, user_id: str, session_id: str, activity: str):
        """Update collaborator activity"""
        if (session_id in self.active_sessions and 
            user_id in self.active_sessions[session_id]['collaborators']):
            
            self.active_sessions[session_id]['collaborators'][user_id]['last_activity'] = datetime.now().isoformat()
            self.active_sessions[session_id]['collaborators'][user_id]['current_activity'] = activity
            
            return True
        return False
    
    def get_collaborators(self, session_id: str) -> Dict[str, Any]:
        """Get list of collaborators for a session"""
        if session_id in self.active_sessions:
            return self.active_sessions[session_id]['collaborators']
        return {}
    
    def check_permissions(self, user_id: str, session_id: str, action: str) -> bool:
        """Check if user has permission for specific action"""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            
            # Owner has all permissions
            if user_id == session['owner']:
                return True
            
            # Check collaborator permissions
            if user_id in session['collaborators']:
                permissions = session['collaborators'][user_id]['permissions']
                return permissions.get(action, False)
        
        return False
    
    def broadcast_change(self, session_id: str, change_data: Dict[str, Any], sender_id: str):
        """Broadcast changes to all collaborators"""
        if session_id in self.active_sessions:
            # In a real implementation, this would use WebSockets or similar
            # For now, just log the change
            change_data['broadcasted_at'] = datetime.now().isoformat()
            change_data['sender'] = sender_id
            
            # Store change for other collaborators to retrieve
            if 'pending_changes' not in self.active_sessions[session_id]:
                self.active_sessions[session_id]['pending_changes'] = []
            
            self.active_sessions[session_id]['pending_changes'].append(change_data)
            
            return True
        return False
    
    def get_pending_changes(self, user_id: str, session_id: str) -> List[Dict[str, Any]]:
        """Get pending changes for a user"""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            
            if 'pending_changes' in session:
                # Filter out changes from the requesting user
                pending_changes = [
                    change for change in session['pending_changes'] 
                    if change.get('sender') != user_id
                ]
                
                # Clear the changes after retrieval
                session['pending_changes'] = []
                
                return pending_changes
        
        return []
