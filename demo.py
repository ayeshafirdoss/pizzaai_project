"""
Demo script showing the complete pizza ordering workflow
"""

import time
import os
from dotenv import load_dotenv
from agents.pizza_ordering_agent import PizzaOrderingAgent
from agents.scheduling_agent import SchedulingAgent

# Load environment variables
load_dotenv()

def main():
    print("=" * 60)
    print("PIZZA AI - Complete Workflow Demo")
    print("=" * 60)
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n[WARNING] OPENAI_API_KEY not set in environment")
        print("Please set it before running the demo:")
        print("  export OPENAI_API_KEY='your-key-here'")
        print("\nContinuing with demo (will fail at LLM calls)...\n")
    
    # Initialize agents
    print("\n[1] Initializing agents...")
    try:
        ordering_agent = PizzaOrderingAgent()
        scheduling_agent = SchedulingAgent()
        print("[OK] Agents initialized successfully")
    except Exception as e:
        print(f"[ERROR] Error initializing agents: {e}")
        return
    
    # Demo: Order a pizza
    print("\n[2] Processing pizza order...")
    print("-" * 60)
    user_request = "I'd like to order a large Margherita pizza"
    print(f"User: {user_request}")
    
    result = ordering_agent.process_order(user_request)
    
    if result.get("success"):
        order = result.get("order", {})
        print(f"\n[SUCCESS] Order successful!")
        print(f"   Order ID: {order.get('order_id')}")
        print(f"   Pizza: {order.get('pizza_name')}")
        print(f"   Size: {order.get('size')}")
        print(f"   Total: ${order.get('total_price')}")
        print(f"   Estimated time: {order.get('estimated_preparation_time')} minutes")
    else:
        print(f"\n[FAIL] Order failed: {result.get('error')}")
        return
    
    # Wait a moment for A2A communication
    print("\n[3] Waiting for scheduling agent to process...")
    time.sleep(2)
    
    # Check scheduled deliveries
    print("\n[4] Checking scheduled deliveries...")
    deliveries = scheduling_agent.get_scheduled_deliveries()
    if deliveries:
        for order_id, delivery in deliveries.items():
            print(f"\n[DELIVERY] Delivery scheduled:")
            print(f"   Order ID: {order_id}")
            print(f"   Title: {delivery.get('title')}")
            print(f"   Scheduled time: {delivery.get('start_time')}")
            if 'reminder' in delivery:
                print(f"   Reminder: {delivery.get('reminder')}")
    else:
        print("   No deliveries scheduled yet")
    
    # Demo: Check order status
    print("\n[5] Checking order status...")
    order_id = result.get("order", {}).get("order_id")
    if order_id:
        status_result = ordering_agent.get_order_status(order_id)
        if status_result.get("success"):
            status = status_result.get("status", {})
            print(f"   Order ID: {status.get('order_id')}")
            print(f"   Status: {status.get('status')}")
            print(f"   Estimated time: {status.get('estimated_time')} minutes")
    
    print("\n" + "=" * 60)
    print("[SUCCESS] Demo complete!")
    print("=" * 60)

if __name__ == '__main__':
    main()

