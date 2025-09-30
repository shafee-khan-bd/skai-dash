#!/usr/bin/env python3
"""
Event Bus for SKAI-DASH
Decouples chatbot from visualization dashboard using event-driven architecture
"""

import threading
from typing import Dict, Any, List, Callable, Optional
from datetime import datetime
from enum import Enum
import queue
import json

class EventType(Enum):
    """Event types for the application"""
    DATA_UPLOADED = "data_uploaded"
    ANALYSIS_COMPLETED = "analysis_completed"
    VISUALIZATION_REQUESTED = "visualization_requested"
    DASHBOARD_REQUESTED = "dashboard_requested"
    CODE_GENERATED = "code_generated"
    SESSION_UPDATED = "session_updated"
    USER_ACTION = "user_action"

class Event:
    """Event object for the event bus"""
    
    def __init__(self, event_type: EventType, data: Dict[str, Any], source: str = "unknown"):
        self.event_type = event_type
        self.data = data
        self.source = source
        self.timestamp = datetime.now().isoformat()
        self.event_id = f"{event_type.value}_{int(datetime.now().timestamp() * 1000)}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary"""
        return {
            'event_id': self.event_id,
            'event_type': self.event_type.value,
            'data': self.data,
            'source': self.source,
            'timestamp': self.timestamp
        }

class EventBus:
    """Event bus for decoupling components"""
    
    def __init__(self):
        self.subscribers: Dict[EventType, List[Callable]] = {}
        self.event_queue = queue.Queue()
        self.event_history: List[Event] = []
        self.max_history = 100
        self._lock = threading.Lock()
        
        # Start event processing thread
        self._processing = True
        self._thread = threading.Thread(target=self._process_events, daemon=True)
        self._thread.start()
    
    def subscribe(self, event_type: EventType, callback: Callable):
        """Subscribe to an event type"""
        with self._lock:
            if event_type not in self.subscribers:
                self.subscribers[event_type] = []
            self.subscribers[event_type].append(callback)
    
    def unsubscribe(self, event_type: EventType, callback: Callable):
        """Unsubscribe from an event type"""
        with self._lock:
            if event_type in self.subscribers:
                try:
                    self.subscribers[event_type].remove(callback)
                except ValueError:
                    pass
    
    def publish(self, event: Event):
        """Publish an event"""
        # Add to history
        with self._lock:
            self.event_history.append(event)
            if len(self.event_history) > self.max_history:
                self.event_history.pop(0)
        
        # Add to queue for processing
        self.event_queue.put(event)
    
    def publish_sync(self, event_type: EventType, data: Dict[str, Any], source: str = "unknown"):
        """Publish an event synchronously (immediate processing)"""
        print(f"🔍 [DEBUG] EventBus.publish_sync called: {event_type.value} from {source}")
        event = Event(event_type, data, source)
        
        # Add to history
        with self._lock:
            self.event_history.append(event)
            if len(self.event_history) > self.max_history:
                self.event_history.pop(0)
        
        print(f"🔍 [DEBUG] Processing event immediately")
        # Process immediately
        self._process_event(event)
        print(f"🔍 [DEBUG] Event processed")
    
    def _process_events(self):
        """Process events from the queue"""
        while self._processing:
            try:
                event = self.event_queue.get(timeout=1)
                self._process_event(event)
                self.event_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error processing event: {e}")
    
    def _process_event(self, event: Event):
        """Process a single event"""
        print(f"🔍 [DEBUG] Processing event: {event.event_type.value}")
        callbacks = []
        with self._lock:
            if event.event_type in self.subscribers:
                callbacks = self.subscribers[event.event_type].copy()
        
        print(f"🔍 [DEBUG] Found {len(callbacks)} callbacks for {event.event_type.value}")
        
        # Execute callbacks
        for i, callback in enumerate(callbacks):
            try:
                print(f"🔍 [DEBUG] Executing callback {i+1}/{len(callbacks)}")
                callback(event)
                print(f"✅ [DEBUG] Callback {i+1} executed successfully")
            except Exception as e:
                print(f"❌ [ERROR] Error in event callback {i+1}: {e}")
                import traceback
                traceback.print_exc()
    
    def get_recent_events(self, event_type: Optional[EventType] = None, limit: int = 10) -> List[Event]:
        """Get recent events"""
        with self._lock:
            events = self.event_history.copy()
        
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        
        return events[-limit:] if limit > 0 else events
    
    def clear_history(self):
        """Clear event history"""
        with self._lock:
            self.event_history.clear()
    
    def stop(self):
        """Stop the event bus"""
        self._processing = False
        if self._thread.is_alive():
            self._thread.join(timeout=1)

# Global event bus instance
event_bus = EventBus()
