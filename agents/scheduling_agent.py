"""
Scheduling/Coordination Agent
Coordinates delivery scheduling and communicates with the ordering agent
"""

import os
import json
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from openai import OpenAI
from agents.a2a_communication import A2AMessageBus


class SchedulingAgent:
    """AI agent for scheduling and coordinating deliveries"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        self.client = OpenAI(api_key=self.api_key)
        self.message_bus = A2AMessageBus()
        self.model = os.getenv("AGENT_MODEL", "gpt-4")
        self.scheduled_deliveries = {}
        
        # Start listening for messages
        self.message_bus.subscribe("scheduling_agent", self.handle_message)
    
    def handle_message(self, message: Dict[str, Any]):
        """Handle incoming messages from other agents"""
        message_type = message.get("type")
        
        if message_type == "order_placed":
            self.schedule_delivery(message)
        elif message_type == "status_update":
            self.handle_status_update(message)
    
    def schedule_delivery(self, order_data: Dict[str, Any]):
        """Schedule a delivery for an order"""
        print(f"\n[SCHEDULING AGENT] Processing delivery schedule...")
        print(f"Order ID: {order_data.get('order_id')}")
        
        order_id = order_data.get("order_id")
        estimated_time = order_data.get("estimated_time", 30)
        customer_name = order_data.get("customer_name", "Customer")
        delivery_address = order_data.get("delivery_address", "")
        
        # Calculate delivery time (preparation time + 15 minutes for delivery)
        delivery_time = datetime.now() + timedelta(minutes=estimated_time + 15)
        
        # Create calendar event (simulated)
        event = {
            "order_id": order_id,
            "title": f"Pizza Delivery - {customer_name}",
            "description": f"Delivery to {delivery_address}",
            "start_time": delivery_time.isoformat(),
            "end_time": (delivery_time + timedelta(minutes=30)).isoformat(),
            "status": "scheduled"
        }
        
        self.scheduled_deliveries[order_id] = event
        
        print(f"[SUCCESS] Delivery scheduled for {delivery_time.strftime('%Y-%m-%d %H:%M')}")
        
        # Send confirmation back to ordering agent
        self.message_bus.send_message(
            "pizza_ordering_agent",
            {
                "type": "delivery_scheduled",
                "order_id": order_id,
                "scheduled_time": delivery_time.isoformat(),
                "event": event
            }
        )
        
        # Optionally create a calendar reminder using LLM
        self._create_calendar_reminder(event)
    
    def _create_calendar_reminder(self, event: Dict[str, Any]):
        """Create a calendar reminder using LLM to generate natural language description"""
        prompt = f"""Create a friendly calendar reminder for a pizza delivery:
- Customer: {event.get('title', '').split(' - ')[-1]}
- Address: {event.get('description', '').split(' to ')[-1]}
- Scheduled time: {event.get('start_time', '')}

Make it concise and professional."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful scheduling assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=100
            )
            
            reminder = response.choices[0].message.content
            print(f"[REMINDER] Calendar Reminder: {reminder}")
            event["reminder"] = reminder
        except Exception as e:
            print(f"Error creating reminder: {e}")
    
    def handle_status_update(self, message: Dict[str, Any]):
        """Handle order status updates"""
        order_id = message.get("order_id")
        status = message.get("status")
        
        if order_id in self.scheduled_deliveries:
            self.scheduled_deliveries[order_id]["status"] = status
            print(f"[STATUS] Status updated for order {order_id}: {status}")
    
    def get_scheduled_deliveries(self) -> Dict[str, Any]:
        """Get all scheduled deliveries"""
        return self.scheduled_deliveries
    
    def suggest_optimal_delivery_time(self, order_data: Dict[str, Any]) -> str:
        """Suggest optimal delivery time using AI"""
        prompt = f"""Given a pizza order with:
- Estimated preparation time: {order_data.get('estimated_time', 30)} minutes
- Current time: {datetime.now().isoformat()}
- Delivery address: {order_data.get('delivery_address', '')}

Suggest an optimal delivery time. Consider:
1. Preparation time
2. Travel time to address
3. Time of day (avoid rush hours if possible)

Return only the suggested delivery time in ISO format."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a logistics optimization assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=50
            )
            
            suggested_time = response.choices[0].message.content.strip()
            return suggested_time
        except Exception as e:
            print(f"Error suggesting delivery time: {e}")
            # Fallback
            return (datetime.now() + timedelta(minutes=45)).isoformat()


if __name__ == "__main__":
    # Example usage
    agent = SchedulingAgent()
    
    # Simulate receiving an order
    test_order = {
        "type": "order_placed",
        "order_id": "test-123",
        "estimated_time": 25,
        "customer_name": "John Doe",
        "delivery_address": "456 Oak Avenue"
    }
    
    agent.handle_message(test_order)
    print("\nScheduled deliveries:", json.dumps(agent.get_scheduled_deliveries(), indent=2))

