"""
MCP Client for communicating with MCP servers
"""

import json
import subprocess
import sys
from typing import Dict, Any, List, Optional


class MCPClient:
    """Client for interacting with MCP servers via stdio"""
    
    def __init__(self, server_command: List[str]):
        self.server_command = server_command
        self.process = None
        
    def start(self):
        """Start the MCP server process"""
        self.process = subprocess.Popen(
            self.server_command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
    
    def stop(self):
        """Stop the MCP server process"""
        if self.process:
            self.process.terminate()
            self.process.wait()
    
    def _send_request(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send a request to the MCP server"""
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params
        }
        
        request_json = json.dumps(request) + "\n"
        self.process.stdin.write(request_json)
        self.process.stdin.flush()
        
        # Read response
        response_line = self.process.stdout.readline()
        response = json.loads(response_line)
        
        if "error" in response:
            raise Exception(f"MCP Error: {response['error']}")
        
        return response.get("result", {})
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools from the MCP server"""
        result = self._send_request("tools/list", {})
        return result.get("tools", [])
    
    def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool on the MCP server"""
        result = self._send_request("tools/call", {
            "name": name,
            "arguments": arguments
        })
        return result


class HTTPMCPClient:
    """Simplified HTTP-based MCP client for easier integration"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        import requests
        self.requests = requests
    
    def get_menu(self) -> Dict[str, Any]:
        """Get the pizza menu"""
        response = self.requests.get(f"{self.base_url}/menu")
        response.raise_for_status()
        return response.json()
    
    def get_pizza_details(self, pizza_id: int) -> Dict[str, Any]:
        """Get details of a specific pizza"""
        response = self.requests.get(f"{self.base_url}/menu/{pizza_id}")
        response.raise_for_status()
        return response.json()
    
    def place_order(self, pizza_id: int, size: str, customer_name: str, 
                   delivery_address: str, quantity: int = 1, 
                   special_instructions: Optional[str] = None) -> Dict[str, Any]:
        """Place a pizza order"""
        data = {
            "pizza_id": pizza_id,
            "size": size,
            "quantity": quantity,
            "customer_name": customer_name,
            "delivery_address": delivery_address
        }
        if special_instructions:
            data["special_instructions"] = special_instructions
        
        response = self.requests.post(f"{self.base_url}/orders", json=data)
        response.raise_for_status()
        return response.json()
    
    def get_order(self, order_id: str) -> Dict[str, Any]:
        """Get order details"""
        response = self.requests.get(f"{self.base_url}/orders/{order_id}")
        response.raise_for_status()
        return response.json()
    
    def get_order_status(self, order_id: str) -> Dict[str, Any]:
        """Get order status"""
        response = self.requests.get(f"{self.base_url}/orders/{order_id}/status")
        response.raise_for_status()
        return response.json()

