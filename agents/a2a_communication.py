"""
Agent-to-Agent (A2A) Communication System
Enables communication between different AI agents
"""

from typing import Dict, Any, Callable, List
import threading
import queue
import json


class A2AMessageBus:
    """Message bus for agent-to-agent communication"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(A2AMessageBus, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.subscribers: Dict[str, List[Callable]] = {}
        self.message_queue = queue.Queue()
        self.running = False
        self._initialized = True
        
        # Start message processing thread
        self.start()
    
    def start(self):
        """Start the message processing thread"""
        if not self.running:
            self.running = True
            thread = threading.Thread(target=self._process_messages, daemon=True)
            thread.start()
    
    def stop(self):
        """Stop the message processing thread"""
        self.running = False
    
    def subscribe(self, agent_name: str, callback: Callable):
        """Subscribe an agent to receive messages"""
        if agent_name not in self.subscribers:
            self.subscribers[agent_name] = []
        self.subscribers[agent_name].append(callback)
        print(f"[OK] {agent_name} subscribed to message bus")
    
    def unsubscribe(self, agent_name: str, callback: Callable):
        """Unsubscribe an agent from receiving messages"""
        if agent_name in self.subscribers:
            if callback in self.subscribers[agent_name]:
                self.subscribers[agent_name].remove(callback)
    
    def send_message(self, target_agent: str, message: Dict[str, Any]):
        """Send a message to a specific agent"""
        message_with_target = {
            "target": target_agent,
            "timestamp": self._get_timestamp(),
            **message
        }
        
        self.message_queue.put(message_with_target)
        print(f"[MSG] Message sent to {target_agent}: {message.get('type', 'unknown')}")
    
    def broadcast(self, message: Dict[str, Any]):
        """Broadcast a message to all subscribed agents"""
        for agent_name in self.subscribers.keys():
            self.send_message(agent_name, message)
    
    def _process_messages(self):
        """Process messages from the queue"""
        while self.running:
            try:
                message = self.message_queue.get(timeout=1)
                target = message.get("target")
                
                if target in self.subscribers:
                    for callback in self.subscribers[target]:
                        try:
                            callback(message)
                        except Exception as e:
                            print(f"Error in callback for {target}: {e}")
                else:
                    print(f"[WARN] No subscribers for agent: {target}")
                    
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error processing message: {e}")
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_subscribers(self) -> List[str]:
        """Get list of subscribed agents"""
        return list(self.subscribers.keys())


class A2AMessage:
    """Message structure for A2A communication"""
    
    def __init__(self, message_type: str, payload: Dict[str, Any], sender: str = None):
        self.type = message_type
        self.payload = payload
        self.sender = sender
        self.timestamp = self._get_timestamp()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary"""
        return {
            "type": self.type,
            "payload": self.payload,
            "sender": self.sender,
            "timestamp": self.timestamp
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'A2AMessage':
        """Create message from dictionary"""
        return cls(
            message_type=data.get("type"),
            payload=data.get("payload", {}),
            sender=data.get("sender")
        )
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()

