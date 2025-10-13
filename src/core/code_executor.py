"""
Code Execution Engine
Safely executes generated Streamlit code and manages dynamic dashboard updates
"""

import streamlit as st
import sys
import os
import tempfile
import subprocess
from typing import Dict, Any, Optional, List
from datetime import datetime
import pandas as pd
import traceback


class CodeExecutor:
    """Safe code execution engine for generated Streamlit dashboards"""
    
    def __init__(self):
        self.execution_history = []
        self.max_history_size = 50
    
    def execute_dashboard_code(self, code: str, data: pd.DataFrame, 
                             execution_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute generated dashboard code safely
        
        Args:
            code: Generated Streamlit dashboard code
            data: DataFrame to use in execution
            execution_context: Optional execution context
            
        Returns:
            Execution result with status and metadata
        """
        try:
            # Prepare execution environment
            exec_globals = self._prepare_execution_environment(data, execution_context)
            
            # Execute the code
            exec_result = self._safe_execute(code, exec_globals)
            
            # Record execution
            execution_record = {
                'timestamp': datetime.now().isoformat(),
                'status': 'success',
                'execution_time': exec_result.get('execution_time', 0),
                'code_length': len(code),
                'data_shape': data.shape,
                'error': None
            }
            
            self._add_to_history(execution_record)
            
            return {
                'status': 'success',
                'execution_time': exec_result.get('execution_time', 0),
                'metadata': execution_record
            }
            
        except Exception as e:
            # Record failed execution
            execution_record = {
                'timestamp': datetime.now().isoformat(),
                'status': 'error',
                'execution_time': 0,
                'code_length': len(code),
                'data_shape': data.shape,
                'error': str(e),
                'traceback': traceback.format_exc()
            }
            
            self._add_to_history(execution_record)
            
            return {
                'status': 'error',
                'error': str(e),
                'traceback': traceback.format_exc(),
                'metadata': execution_record
            }
    
    def validate_code_syntax(self, code: str) -> Dict[str, Any]:
        """
        Validate code syntax without execution
        
        Args:
            code: Code to validate
            
        Returns:
            Validation result
        """
        try:
            # Try to compile the code
            compile(code, '<string>', 'exec')
            return {
                'status': 'valid',
                'errors': [],
                'warnings': []
            }
        except SyntaxError as e:
            return {
                'status': 'invalid',
                'errors': [{
                    'type': 'SyntaxError',
                    'message': str(e),
                    'line': e.lineno,
                    'column': e.offset
                }],
                'warnings': []
            }
        except Exception as e:
            return {
                'status': 'error',
                'errors': [{
                    'type': type(e).__name__,
                    'message': str(e)
                }],
                'warnings': []
            }
    
    def create_dashboard_file(self, code: str, filename: str = None) -> str:
        """
        Create a temporary dashboard file for execution
        
        Args:
            code: Dashboard code
            filename: Optional filename
            
        Returns:
            Path to created file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"dashboard_{timestamp}.py"
        
        # Create temporary file
        temp_dir = tempfile.mkdtemp(prefix="skai_dash_")
        file_path = os.path.join(temp_dir, filename)
        
        # Write code to file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(code)
        
        return file_path
    
    def run_dashboard_file(self, file_path: str) -> Dict[str, Any]:
        """
        Run dashboard file as Streamlit app
        
        Args:
            file_path: Path to dashboard file
            
        Returns:
            Execution result
        """
        try:
            # Run streamlit app
            result = subprocess.run([
                sys.executable, '-m', 'streamlit', 'run', file_path,
                '--server.headless', 'true',
                '--server.port', '8502'  # Use different port
            ], capture_output=True, text=True, timeout=30)
            
            return {
                'status': 'success' if result.returncode == 0 else 'error',
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode
            }
            
        except subprocess.TimeoutExpired:
            return {
                'status': 'timeout',
                'error': 'Dashboard execution timed out'
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def _prepare_execution_environment(self, data: pd.DataFrame, 
                                     execution_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Prepare execution environment with required imports and variables"""
        exec_globals = {
            '__builtins__': __builtins__,
            'st': st,
            'pd': pd,
            'df': data,
            'len': len,
            'str': str,
            'int': int,
            'float': float,
            'list': list,
            'dict': dict,
            'tuple': tuple,
            'set': set,
            'range': range,
            'enumerate': enumerate,
            'zip': zip,
            'map': map,
            'filter': filter,
            'sorted': sorted,
            'sum': sum,
            'min': min,
            'max': max,
            'abs': abs,
            'round': round,
            'bool': bool,
            'type': type,
            'isinstance': isinstance,
            'hasattr': hasattr,
            'getattr': getattr,
            'setattr': setattr,
            'dir': dir,
            'vars': vars,
            'locals': locals,
            'globals': globals
        }
        
        # Add execution context if provided
        if execution_context:
            exec_globals.update(execution_context)
        
        return exec_globals
    
    def _safe_execute(self, code: str, exec_globals: Dict[str, Any]) -> Dict[str, Any]:
        """Safely execute code with error handling and timing"""
        start_time = datetime.now()
        
        try:
            # Execute the code
            exec(code, exec_globals)
            
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            return {
                'execution_time': execution_time,
                'success': True
            }
            
        except Exception as e:
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            raise e
    
    def _add_to_history(self, execution_record: Dict[str, Any]) -> None:
        """Add execution record to history"""
        self.execution_history.append(execution_record)
        
        # Limit history size
        if len(self.execution_history) > self.max_history_size:
            self.execution_history = self.execution_history[-self.max_history_size:]
    
    def get_execution_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent execution history"""
        return self.execution_history[-limit:]
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get execution statistics"""
        if not self.execution_history:
            return {
                'total_executions': 0,
                'successful_executions': 0,
                'failed_executions': 0,
                'average_execution_time': 0,
                'success_rate': 0
            }
        
        total_executions = len(self.execution_history)
        successful_executions = sum(1 for record in self.execution_history if record['status'] == 'success')
        failed_executions = total_executions - successful_executions
        
        execution_times = [record['execution_time'] for record in self.execution_history if record['execution_time'] > 0]
        average_execution_time = sum(execution_times) / len(execution_times) if execution_times else 0
        
        success_rate = (successful_executions / total_executions) * 100 if total_executions > 0 else 0
        
        return {
            'total_executions': total_executions,
            'successful_executions': successful_executions,
            'failed_executions': failed_executions,
            'average_execution_time': average_execution_time,
            'success_rate': success_rate
        }
    
    def clear_history(self) -> None:
        """Clear execution history"""
        self.execution_history = []
    
    def export_dashboard_code(self, code: str, filename: str = None) -> str:
        """
        Export dashboard code to file
        
        Args:
            code: Dashboard code to export
            filename: Optional filename
            
        Returns:
            Path to exported file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"skai_dashboard_{timestamp}.py"
        
        # Create exports directory if it doesn't exist
        exports_dir = "exports"
        os.makedirs(exports_dir, exist_ok=True)
        
        file_path = os.path.join(exports_dir, filename)
        
        # Write code to file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(code)
        
        return file_path
    
    def create_dashboard_preview(self, code: str, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Create a preview of the dashboard without full execution
        
        Args:
            code: Dashboard code
            data: DataFrame to use
            
        Returns:
            Preview information
        """
        try:
            # Validate syntax
            validation_result = self.validate_code_syntax(code)
            if validation_result['status'] != 'valid':
                return {
                    'status': 'error',
                    'error': 'Invalid syntax',
                    'details': validation_result
                }
            
            # Extract key information from code
            preview_info = {
                'status': 'success',
                'code_length': len(code),
                'lines_of_code': len(code.split('\n')),
                'has_sidebar': 'st.sidebar' in code,
                'has_plots': 'px.' in code or 'go.' in code,
                'has_metrics': 'st.metric' in code,
                'has_dataframe': 'st.dataframe' in code,
                'has_charts': 'st.plotly_chart' in code,
                'estimated_complexity': self._estimate_complexity(code),
                'suggested_improvements': self._suggest_improvements(code)
            }
            
            return preview_info
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def _estimate_complexity(self, code: str) -> str:
        """Estimate code complexity"""
        lines = len(code.split('\n'))
        functions = code.count('def ')
        classes = code.count('class ')
        imports = code.count('import ')
        
        if lines < 50:
            complexity = 'Simple'
        elif lines < 150:
            complexity = 'Medium'
        else:
            complexity = 'Complex'
        
        return complexity
    
    def _suggest_improvements(self, code: str) -> List[str]:
        """Suggest improvements for the generated code"""
        suggestions = []
        
        if 'st.plotly_chart' not in code:
            suggestions.append("Consider adding interactive plots for better visualization")
        
        if 'st.sidebar' not in code:
            suggestions.append("Consider adding sidebar controls for user interaction")
        
        if 'st.metric' not in code:
            suggestions.append("Consider adding key metrics for data overview")
        
        if 'st.dataframe' not in code:
            suggestions.append("Consider adding data preview for transparency")
        
        if 'use_container_width=True' not in code:
            suggestions.append("Consider using full container width for better layout")
        
        return suggestions
