#!/usr/bin/env python3
"""
Performance Optimizer for SKAI-DASH
Handles caching, lazy loading, and performance monitoring
"""

import time
import functools
import hashlib
import pickle
import os
from typing import Dict, Any, Optional, Callable, List
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

class PerformanceOptimizer:
    """Performance optimization system with caching and monitoring"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.cache_dir = Path("data/cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Performance monitoring
        self.performance_metrics = {}
        self.cache_hits = 0
        self.cache_misses = 0
        
        # Thread pool for parallel processing
        self.thread_pool = ThreadPoolExecutor(max_workers=4)
        
        # Cache settings
        self.cache_ttl = 3600  # 1 hour default
        self.max_cache_size = 100  # Maximum number of cached items
        
    def cache_result(self, ttl: int = None):
        """Decorator to cache function results"""
        cache_ttl = ttl or self.cache_ttl
        
        def decorator(func: Callable):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                # Generate cache key
                cache_key = self._generate_cache_key(func.__name__, args, kwargs)
                cache_file = self.cache_dir / f"{cache_key}.pkl"
                
                # Check if cache exists and is valid
                if cache_file.exists():
                    cache_time = datetime.fromtimestamp(cache_file.stat().st_mtime)
                    if datetime.now() - cache_time < timedelta(seconds=cache_ttl):
                        try:
                            with open(cache_file, 'rb') as f:
                                result = pickle.load(f)
                            self.cache_hits += 1
                            return result
                        except Exception:
                            # Cache corrupted, remove it
                            cache_file.unlink()
                
                # Cache miss - execute function and cache result
                self.cache_misses += 1
                result = func(*args, **kwargs)
                
                try:
                    with open(cache_file, 'wb') as f:
                        pickle.dump(result, f)
                except Exception:
                    # Cache write failed, continue without caching
                    pass
                
                return result
            
            return wrapper
        return decorator
    
    def _generate_cache_key(self, func_name: str, args: tuple, kwargs: dict) -> str:
        """Generate a unique cache key for function arguments"""
        # Create a hash of the function name and arguments
        key_data = {
            'func': func_name,
            'args': args,
            'kwargs': sorted(kwargs.items()) if kwargs else {}
        }
        
        # Convert to string and hash
        key_str = str(key_data)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def lazy_load_data(self, file_path: str, chunk_size: int = 10000) -> pd.DataFrame:
        """Lazy load large datasets with chunking"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Get file size to determine if chunking is needed
        file_size = os.path.getsize(file_path)
        
        if file_size > 50 * 1024 * 1024:  # 50MB threshold
            # For large files, load in chunks
            return self._load_large_file_chunked(file_path, chunk_size)
        else:
            # For smaller files, load normally
            return pd.read_csv(file_path)
    
    def _load_large_file_chunked(self, file_path: str, chunk_size: int) -> pd.DataFrame:
        """Load large files in chunks for better memory management"""
        chunks = []
        
        try:
            for chunk in pd.read_csv(file_path, chunksize=chunk_size):
                chunks.append(chunk)
                
                # Limit memory usage by processing chunks
                if len(chunks) > 10:  # Keep only last 10 chunks in memory
                    # Process and combine chunks
                    combined = pd.concat(chunks[:5], ignore_index=True)
                    chunks = chunks[5:]
                    
                    # Yield combined chunk for processing
                    yield combined
            
            # Combine remaining chunks
            if chunks:
                yield pd.concat(chunks, ignore_index=True)
                
        except Exception as e:
            print(f"Error loading file in chunks: {e}")
            # Fallback to normal loading
            return pd.read_csv(file_path)
    
    def optimize_dataframe_operations(self, df: pd.DataFrame) -> pd.DataFrame:
        """Optimize DataFrame for better performance"""
        optimized_df = df.copy()
        
        # Optimize data types
        for col in optimized_df.columns:
            if optimized_df[col].dtype == 'object':
                # Try to convert to numeric if possible
                try:
                    optimized_df[col] = pd.to_numeric(optimized_df[col], errors='ignore')
                except:
                    pass
            
            # Convert to category for low cardinality string columns
            if optimized_df[col].dtype == 'object':
                unique_ratio = optimized_df[col].nunique() / len(optimized_df)
                if unique_ratio < 0.5:  # Less than 50% unique values
                    optimized_df[col] = optimized_df[col].astype('category')
        
        # Optimize memory usage
        optimized_df = optimized_df.copy()
        
        return optimized_df
    
    def parallel_data_processing(self, data_list: List[pd.DataFrame], processing_func: Callable) -> List[Any]:
        """Process multiple datasets in parallel"""
        results = []
        
        # Submit tasks to thread pool
        futures = []
        for data in data_list:
            future = self.thread_pool.submit(processing_func, data)
            futures.append(future)
        
        # Collect results
        for future in as_completed(futures):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                print(f"Error in parallel processing: {e}")
                results.append(None)
        
        return results
    
    def monitor_performance(self, operation_name: str):
        """Decorator to monitor function performance"""
        def decorator(func: Callable):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                
                try:
                    result = func(*args, **kwargs)
                    execution_time = time.time() - start_time
                    
                    # Record performance metrics
                    if operation_name not in self.performance_metrics:
                        self.performance_metrics[operation_name] = {
                            'total_time': 0,
                            'call_count': 0,
                            'avg_time': 0,
                            'max_time': 0,
                            'min_time': float('inf')
                        }
                    
                    metrics = self.performance_metrics[operation_name]
                    metrics['total_time'] += execution_time
                    metrics['call_count'] += 1
                    metrics['avg_time'] = metrics['total_time'] / metrics['call_count']
                    metrics['max_time'] = max(metrics['max_time'], execution_time)
                    metrics['min_time'] = min(metrics['min_time'], execution_time)
                    
                    return result
                    
                except Exception as e:
                    execution_time = time.time() - start_time
                    print(f"Performance monitoring: {operation_name} failed after {execution_time:.3f}s: {e}")
                    raise
            
            return wrapper
        return decorator
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get comprehensive performance report"""
        report = {
            'cache_stats': {
                'hits': self.cache_hits,
                'misses': self.cache_misses,
                'hit_rate': self.cache_hits / (self.cache_hits + self.cache_misses) if (self.cache_hits + self.cache_misses) > 0 else 0
            },
            'operation_metrics': self.performance_metrics,
            'cache_size': len(list(self.cache_dir.glob("*.pkl"))),
            'cache_directory': str(self.cache_dir)
        }
        
        return report
    
    def clear_cache(self, older_than_hours: int = 24):
        """Clear old cache files"""
        cutoff_time = datetime.now() - timedelta(hours=older_than_hours)
        cleared_count = 0
        
        for cache_file in self.cache_dir.glob("*.pkl"):
            file_time = datetime.fromtimestamp(cache_file.stat().st_mtime)
            if file_time < cutoff_time:
                cache_file.unlink()
                cleared_count += 1
        
        return cleared_count
    
    def optimize_for_streamlit(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Optimize data specifically for Streamlit display"""
        optimizations = {
            'original_shape': df.shape,
            'original_memory': df.memory_usage(deep=True).sum(),
            'optimizations_applied': []
        }
        
        # Sample large datasets for preview
        if len(df) > 10000:
            sample_size = min(5000, len(df))
            df_preview = df.sample(n=sample_size, random_state=42)
            optimizations['preview_data'] = df_preview
            optimizations['optimizations_applied'].append(f"Sampled {sample_size} rows for preview")
        else:
            optimizations['preview_data'] = df
        
        # Optimize data types
        optimized_df = self.optimize_dataframe_operations(df)
        optimizations['optimized_data'] = optimized_df
        optimizations['optimized_memory'] = optimized_df.memory_usage(deep=True).sum()
        optimizations['memory_reduction'] = optimizations['original_memory'] - optimizations['optimized_memory']
        
        if optimizations['memory_reduction'] > 0:
            optimizations['optimizations_applied'].append(f"Reduced memory usage by {optimizations['memory_reduction'] / 1024 / 1024:.2f} MB")
        
        return optimizations
    
    def batch_process_visualizations(self, data_list: List[pd.DataFrame], plot_configs: List[Dict[str, Any]]) -> List[Any]:
        """Process multiple visualizations in batch for better performance"""
        if len(data_list) != len(plot_configs):
            raise ValueError("Data list and plot configs must have the same length")
        
        # Group similar operations together
        grouped_operations = {}
        for i, (data, config) in enumerate(zip(data_list, plot_configs)):
            plot_type = config.get('plot_type', 'unknown')
            if plot_type not in grouped_operations:
                grouped_operations[plot_type] = []
            grouped_operations[plot_type].append((i, data, config))
        
        # Process each group in parallel
        results = [None] * len(data_list)
        
        for plot_type, operations in grouped_operations.items():
            # Process similar plot types together
            for idx, data, config in operations:
                try:
                    # This would integrate with the actual plotting system
                    results[idx] = self._create_optimized_plot(data, config)
                except Exception as e:
                    print(f"Error creating plot {idx}: {e}")
                    results[idx] = None
        
        return results
    
    def _create_optimized_plot(self, data: pd.DataFrame, config: Dict[str, Any]) -> Any:
        """Create optimized plot based on configuration"""
        # This would integrate with Plotly or other plotting libraries
        # For now, return a placeholder
        return {
            'plot_type': config.get('plot_type', 'unknown'),
            'data_shape': data.shape,
            'config': config
        }
    
    def cleanup(self):
        """Cleanup resources"""
        self.thread_pool.shutdown(wait=True)
        
        # Clear old cache
        self.clear_cache(older_than_hours=1)


class AsyncDataProcessor:
    """Asynchronous data processing for better user experience"""
    
    def __init__(self):
        self.processing_queue = []
        self.results = {}
        self.is_processing = False
    
    def queue_analysis(self, data: pd.DataFrame, analysis_type: str, callback: Callable = None):
        """Queue data analysis for background processing"""
        analysis_id = hashlib.md5(str(time.time()).encode()).hexdigest()[:8]
        
        self.processing_queue.append({
            'id': analysis_id,
            'data': data,
            'analysis_type': analysis_type,
            'callback': callback,
            'status': 'queued',
            'created_at': datetime.now()
        })
        
        # Start processing if not already running
        if not self.is_processing:
            self._start_background_processing()
        
        return analysis_id
    
    def _start_background_processing(self):
        """Start background processing thread"""
        def process_queue():
            self.is_processing = True
            
            while self.processing_queue:
                task = self.processing_queue.pop(0)
                task['status'] = 'processing'
                
                try:
                    # Simulate processing time
                    time.sleep(0.1)
                    
                    # Process the task
                    result = self._process_analysis_task(task)
                    
                    task['status'] = 'completed'
                    task['result'] = result
                    
                    # Call callback if provided
                    if task['callback']:
                        task['callback'](result)
                    
                    self.results[task['id']] = task
                    
                except Exception as e:
                    task['status'] = 'failed'
                    task['error'] = str(e)
                    self.results[task['id']] = task
            
            self.is_processing = False
        
        # Start processing in background thread
        thread = threading.Thread(target=process_queue)
        thread.daemon = True
        thread.start()
    
    def _process_analysis_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Process individual analysis task"""
        # This would integrate with the actual analysis system
        return {
            'analysis_id': task['id'],
            'analysis_type': task['analysis_type'],
            'data_shape': task['data'].shape,
            'processed_at': datetime.now().isoformat()
        }
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Get status of a queued task"""
        if task_id in self.results:
            return self.results[task_id]
        
        # Check if still in queue
        for task in self.processing_queue:
            if task['id'] == task_id:
                return task
        
        return {'status': 'not_found'}
