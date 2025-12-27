"""
Pizza Ordering Agent
AI agent that processes natural language pizza orders and interacts with the MCP server
"""

import os
import json
from typing import Dict, Any, Optional
from openai import OpenAI
from agents.mcp_client import HTTPMCPClient
from agents.a2a_communication import A2AMessageBus


class PizzaOrderingAgent:
    """AI agent for processing pizza orders via natural language"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        self.client = OpenAI(api_key=self.api_key)
        self.mcp_client = HTTPMCPClient()
        self.message_bus = A2AMessageBus()
        self.model = os.getenv("AGENT_MODEL", "gpt-4")
        
    def _extract_order_info(self, user_message: str) -> Dict[str, Any]:
        """Extract order information from natural language using LLM"""
        system_prompt = """You are a pizza ordering assistant. Extract the following information from the user's message:
- pizza_name: The name or type of pizza (e.g., "Margherita", "Pepperoni")
- size: The size (small, medium, or large)
- quantity: Number of pizzas (default: 1)
- customer_name: Name of the customer (if mentioned, otherwise use "Customer")
- delivery_address: Delivery address (if mentioned, otherwise use "123 Main St")
- special_instructions: Any special instructions

Return ONLY a JSON object with these fields. If information is missing, use reasonable defaults."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            order_info = json.loads(response.choices[0].message.content)
            return order_info
        except Exception as e:
            print(f"Error extracting order info: {e}")
            # Fallback to simple parsing
            return {
                "pizza_name": "Margherita",
                "size": "large",
                "quantity": 1,
                "customer_name": "Customer",
                "delivery_address": "123 Main St"
            }
    
    def _find_pizza_id(self, pizza_name: str) -> Optional[int]:
        """Find pizza ID by name"""
        menu = self.mcp_client.get_menu()
        pizza_name_lower = pizza_name.lower()
        
        for item in menu.get("items", []):
            if pizza_name_lower in item["name"].lower():
                return item["id"]
        
        # Default to first pizza if not found
        if menu.get("items"):
            return menu["items"][0]["id"]
        
        return None
    
    def process_order(self, user_message: str) -> Dict[str, Any]:
        """Process a pizza order from natural language input"""
        print(f"\n[PIZZA AGENT] Processing order...")
        print(f"User message: {user_message}")
        
        # Extract order information
        order_info = self._extract_order_info(user_message)
        print(f"Extracted order info: {order_info}")
        
        # Get menu to find pizza ID
        pizza_id = self._find_pizza_id(order_info.get("pizza_name", "Margherita"))
        if not pizza_id:
            return {
                "success": False,
                "error": "Could not find pizza in menu"
            }
        
        # Place order via MCP
        try:
            order = self.mcp_client.place_order(
                pizza_id=pizza_id,
                size=order_info.get("size", "large"),
                quantity=order_info.get("quantity", 1),
                customer_name=order_info.get("customer_name", "Customer"),
                delivery_address=order_info.get("delivery_address", "123 Main St"),
                special_instructions=order_info.get("special_instructions")
            )
            
            print(f"[SUCCESS] Order placed successfully!")
            print(f"Order ID: {order['order_id']}")
            print(f"Estimated time: {order['estimated_preparation_time']} minutes")
            
            # Send message to scheduling agent
            self.message_bus.send_message(
                "scheduling_agent",
                {
                    "type": "order_placed",
                    "order_id": order["order_id"],
                    "estimated_time": order["estimated_preparation_time"],
                    "customer_name": order["customer_name"],
                    "delivery_address": order["delivery_address"],
                    "pizza_name": order["pizza_name"]
                }
            )
            
            return {
                "success": True,
                "order": order,
                "message": f"Order placed successfully! Order ID: {order['order_id']}. Estimated preparation time: {order['estimated_preparation_time']} minutes."
            }
        except Exception as e:
            print(f"[ERROR] Error placing order: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_order_status(self, order_id: str) -> Dict[str, Any]:
        """Get the status of an order"""
        try:
            status = self.mcp_client.get_order_status(order_id)
            return {
                "success": True,
                "status": status
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_menu(self) -> Dict[str, Any]:
        """Get the pizza menu"""
        try:
            menu = self.mcp_client.get_menu()
            return {
                "success": True,
                "menu": menu
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


if __name__ == "__main__":
    # Example usage
    agent = PizzaOrderingAgent()
    
    # Test order
    result = agent.process_order("I'd like to order a large Margherita pizza")
    print("\n" + json.dumps(result, indent=2))

