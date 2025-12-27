# Testing Guide - Step by Step Commands

## 🚀 Quick Test (5 minutes)

### Step 1: Install Dependencies

**Open PowerShell or Command Prompt in the project folder:**

```powershell
# Install Python packages
pip install -r requirements.txt

# Install Node.js packages
npm install
```

### Step 2: Set Up Environment

Create a file named `.env` in the project root:

```powershell
# Create .env file (Windows PowerShell)
@"
OPENAI_API_KEY=your_openai_api_key_here
PIZZA_API_URL=http://localhost:8000
AGENT_MODEL=gpt-4
"@ | Out-File -FilePath .env -Encoding utf8
```

**OR manually create `.env` file with:**
```
OPENAI_API_KEY=sk-your-actual-key-here
PIZZA_API_URL=http://localhost:8000
AGENT_MODEL=gpt-4
```

### Step 3: Test Backend API

**Open Terminal 1 (keep it open):**

```powershell
python backend/pizza_api.py
```

**Expected Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**Test in Browser:**
Open: http://localhost:8000/menu

You should see JSON with pizza menu items.

**OR Test with PowerShell:**
```powershell
# Open new PowerShell window (Terminal 2)
curl http://localhost:8000/menu
```

### Step 4: Test the Complete Demo

**In Terminal 2 (new window, backend still running in Terminal 1):**

```powershell
python demo.py
```

**Expected Output:**
```
============================================================
🍕 PIZZA AI - Complete Workflow Demo
============================================================

1️⃣  Initializing agents...
✅ Agents initialized successfully

2️⃣  Processing pizza order...
------------------------------------------------------------
User: I'd like to order a large Margherita pizza
🍕 Pizza Ordering Agent: Processing order...
Extracted order info: {...}
✅ Order placed successfully!
Order ID: abc-123-def-456
Estimated time: 25 minutes

3️⃣  Waiting for scheduling agent to process...
📅 Scheduling Agent: Processing delivery schedule...
✅ Delivery scheduled for 2024-12-27 15:45

4️⃣  Checking scheduled deliveries...
📅 Delivery scheduled:
   Order ID: abc-123-def-456
   Title: Pizza Delivery - Customer
   Scheduled time: 2024-12-27T15:45:00

✅ Demo complete!
```

---

## 🧪 Detailed Component Testing

### Test 1: Backend API Endpoints

**Keep backend running, test in new terminal:**

```powershell
# Test 1: Get Menu
curl http://localhost:8000/menu

# Test 2: Get Specific Pizza
curl http://localhost:8000/menu/1

# Test 3: Place Order
curl -X POST http://localhost:8000/orders -H "Content-Type: application/json" -d '{\"pizza_id\": 1, \"size\": \"large\", \"customer_name\": \"Test User\", \"delivery_address\": \"123 Test St\"}'

# Test 4: Get Order (use order_id from Test 3)
curl http://localhost:8000/orders/YOUR_ORDER_ID

# Test 5: Get Order Status
curl http://localhost:8000/orders/YOUR_ORDER_ID/status
```

### Test 2: OpenAPI to MCP Converter

```powershell
python run_converter.py
```

**Expected Output:**
```
✅ Generated 5 MCP tools
✅ Saved tools.json
🎉 Conversion complete!
```

**Verify generated files:**
```powershell
# Check if tools.json was created
dir mcp-server\tools.json

# Check if server.js exists
dir mcp-server\server.js
```

### Test 3: Pizza Ordering Agent (Standalone)

Create a test file `test_ordering_agent.py`:

```python
from agents.pizza_ordering_agent import PizzaOrderingAgent
import json

# Initialize agent
agent = PizzaOrderingAgent()

# Test 1: Get menu
print("Test 1: Getting menu...")
menu_result = agent.get_menu()
print(json.dumps(menu_result, indent=2))

# Test 2: Process order
print("\nTest 2: Processing order...")
order_result = agent.process_order("I want a large Pepperoni pizza")
print(json.dumps(order_result, indent=2))

# Test 3: Get order status (if order was successful)
if order_result.get("success"):
    order_id = order_result["order"]["order_id"]
    print(f"\nTest 3: Getting status for order {order_id}...")
    status_result = agent.get_order_status(order_id)
    print(json.dumps(status_result, indent=2))
```

Run it:
```powershell
python test_ordering_agent.py
```

### Test 4: Scheduling Agent (Standalone)

Create a test file `test_scheduling_agent.py`:

```python
from agents.scheduling_agent import SchedulingAgent
import json
import time

# Initialize agent
agent = SchedulingAgent()

# Simulate order notification
test_order = {
    "type": "order_placed",
    "order_id": "test-order-123",
    "estimated_time": 25,
    "customer_name": "John Doe",
    "delivery_address": "456 Oak Avenue",
    "pizza_name": "Margherita"
}

print("Sending test order to scheduling agent...")
agent.handle_message(test_order)

# Wait a moment for processing
time.sleep(2)

# Check scheduled deliveries
print("\nScheduled deliveries:")
deliveries = agent.get_scheduled_deliveries()
print(json.dumps(deliveries, indent=2))
```

Run it:
```powershell
python test_scheduling_agent.py
```

### Test 5: A2A Communication

Create a test file `test_a2a.py`:

```python
from agents.a2a_communication import A2AMessageBus
import time

# Get message bus instance
bus = A2AMessageBus()

# Define callback for test agent
def test_callback(message):
    print(f"📨 Received message: {message.get('type')}")
    print(f"   Data: {message}")

# Subscribe test agent
bus.subscribe("test_agent", test_callback)

# Send test message
print("Sending test message...")
bus.send_message("test_agent", {
    "type": "test_message",
    "data": "Hello from A2A!"
})

# Wait for processing
time.sleep(1)

print(f"\nSubscribed agents: {bus.get_subscribers()}")
```

Run it:
```powershell
python test_a2a.py
```

---

## 🔍 Verification Checklist

Run these commands to verify everything is set up correctly:

### Check Python Version
```powershell
python --version
# Should be 3.9 or higher
```

### Check Node.js Version
```powershell
node --version
# Should be 18 or higher
```

### Check Installed Packages
```powershell
# Python packages
pip list | findstr "fastapi openai requests"

# Node packages
npm list
```

### Check Files Exist
```powershell
# Check key files
dir backend\pizza_api.py
dir agents\pizza_ordering_agent.py
dir agents\scheduling_agent.py
dir converter\openapi_to_mcp.py
dir mcp-server\server.js
dir openapi\pizza_api.yaml
```

---

## 🐛 Troubleshooting Tests

### Test: Is Backend Running?

```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000
```

If nothing shows, backend is not running. Start it:
```powershell
python backend/pizza_api.py
```

### Test: Can Connect to Backend?

```powershell
# Test connection
curl http://localhost:8000/
```

Should return: `{"message":"Pizza Ordering API","version":"1.0.0"}`

### Test: OpenAI API Key Valid?

Create `test_openai.py`:
```python
import os
from openai import OpenAI

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("❌ OPENAI_API_KEY not set")
else:
    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say hello"}],
            max_tokens=5
        )
        print("✅ OpenAI API key is valid")
    except Exception as e:
        print(f"❌ OpenAI API error: {e}")
```

Run:
```powershell
python test_openai.py
```

### Test: All Dependencies Installed?

```powershell
python -c "import fastapi, openai, requests, yaml; print('✅ All Python packages installed')"
```

---

## 📊 Expected Test Results

### ✅ Successful Test Outputs

**Backend API:**
- Returns JSON menu
- Creates orders successfully
- Returns order details
- Updates order status

**Ordering Agent:**
- Extracts order information
- Places orders successfully
- Returns order confirmations
- Handles errors gracefully

**Scheduling Agent:**
- Receives order notifications
- Creates delivery schedules
- Generates reminders
- Tracks deliveries

**A2A Communication:**
- Messages are delivered
- Agents receive notifications
- No message loss

### ❌ Common Issues

**Issue: "Module not found"**
```powershell
# Solution: Reinstall dependencies
pip install -r requirements.txt
```

**Issue: "Connection refused"**
```powershell
# Solution: Start backend first
python backend/pizza_api.py
```

**Issue: "OPENAI_API_KEY not set"**
```powershell
# Solution: Create .env file with your key
# See Step 2 above
```

**Issue: "Port 8000 already in use"**
```powershell
# Solution: Change port in .env
# PIZZA_API_URL=http://localhost:8001
# Then update backend/pizza_api.py port
```

---

## 🎯 Quick Test Script

Create `quick_test.py` to test everything at once:

```python
import requests
import os
from agents.pizza_ordering_agent import PizzaOrderingAgent
from agents.scheduling_agent import SchedulingAgent

def test_backend():
    print("1. Testing Backend API...")
    try:
        response = requests.get("http://localhost:8000/menu")
        if response.status_code == 200:
            print("   ✅ Backend is running")
            return True
        else:
            print(f"   ❌ Backend returned {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Backend not accessible: {e}")
        return False

def test_openai():
    print("2. Testing OpenAI API...")
    if not os.getenv("OPENAI_API_KEY"):
        print("   ❌ OPENAI_API_KEY not set")
        return False
    try:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        # Quick test
        client.models.list()
        print("   ✅ OpenAI API key is valid")
        return True
    except Exception as e:
        print(f"   ❌ OpenAI API error: {e}")
        return False

def test_ordering_agent():
    print("3. Testing Ordering Agent...")
    try:
        agent = PizzaOrderingAgent()
        menu = agent.get_menu()
        if menu.get("success"):
            print("   ✅ Ordering agent works")
            return True
        else:
            print("   ❌ Ordering agent failed")
            return False
    except Exception as e:
        print(f"   ❌ Ordering agent error: {e}")
        return False

def test_scheduling_agent():
    print("4. Testing Scheduling Agent...")
    try:
        agent = SchedulingAgent()
        print("   ✅ Scheduling agent initialized")
        return True
    except Exception as e:
        print(f"   ❌ Scheduling agent error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🧪 QUICK TEST SUITE")
    print("=" * 50)
    
    results = []
    results.append(test_backend())
    results.append(test_openai())
    results.append(test_ordering_agent())
    results.append(test_scheduling_agent())
    
    print("\n" + "=" * 50)
    if all(results):
        print("✅ ALL TESTS PASSED!")
    else:
        print("❌ SOME TESTS FAILED")
        print("Check the errors above")
    print("=" * 50)
```

Run:
```powershell
python quick_test.py
```

---

## 🎬 Final Integration Test

Run the complete workflow:

```powershell
# Terminal 1: Start backend
python backend/pizza_api.py

# Terminal 2: Run full demo
python demo.py
```

If you see the complete workflow with order placement and scheduling, **everything is working!** ✅

---

## 📝 Test Results Template

After running tests, note down:

- [ ] Backend API starts successfully
- [ ] Menu endpoint returns data
- [ ] Order placement works
- [ ] Order status checking works
- [ ] OpenAI API key is valid
- [ ] Ordering agent processes orders
- [ ] Scheduling agent receives messages
- [ ] A2A communication works
- [ ] Complete demo runs successfully

**If all checked, your system is ready! 🎉**

