# Quick Start Guide

## Prerequisites Check

Before starting, ensure you have:
- ✅ Python 3.9+ installed
- ✅ Node.js 18+ installed
- ✅ OpenAI API key (get one at https://platform.openai.com/)

## Step-by-Step Setup

### 1. Install Dependencies

**Python:**
```bash
pip install -r requirements.txt
```

**Node.js:**
```bash
npm install
```

### 2. Configure Environment

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=sk-your-key-here
PIZZA_API_URL=http://localhost:8000
AGENT_MODEL=gpt-4
```

### 3. Start the Backend API

Open a terminal and run:
```bash
python backend/pizza_api.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Keep this terminal open!

### 4. Run the Demo

Open a **new terminal** and run:
```bash
python demo.py
```

This will:
1. Initialize both agents
2. Process a sample pizza order
3. Schedule a delivery
4. Show the complete workflow

## Expected Output

```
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
Order ID: abc-123-def
Estimated time: 25 minutes

3️⃣  Waiting for scheduling agent to process...
📅 Scheduling Agent: Processing delivery schedule...
✅ Delivery scheduled for 2024-12-27 15:45

4️⃣  Checking scheduled deliveries...
📅 Delivery scheduled:
   Order ID: abc-123-def
   Title: Pizza Delivery - Customer
   Scheduled time: 2024-12-27T15:45:00

✅ Demo complete!
```

## Troubleshooting

### "OPENAI_API_KEY not set"
- Make sure you created the `.env` file
- Check that the key starts with `sk-`
- Restart your terminal after creating `.env`

### "Connection refused" or "Cannot connect to API"
- Make sure the backend API is running (step 3)
- Check that it's running on port 8000
- Try accessing http://localhost:8000/menu in your browser

### "Module not found" errors
- Run `pip install -r requirements.txt` again
- Make sure you're in the project root directory
- Check that you're using Python 3.9+

### Node.js errors
- Run `npm install` in the project root
- Make sure Node.js 18+ is installed: `node --version`

## Testing Individual Components

### Test the Backend API

```bash
# Get menu
curl http://localhost:8000/menu

# Place an order
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{
    "pizza_id": 1,
    "size": "large",
    "customer_name": "Test User",
    "delivery_address": "123 Test St"
  }'
```

### Test the Converter

```bash
python run_converter.py
```

This generates the MCP server from the OpenAPI spec.

### Test Individual Agents

**Pizza Ordering Agent:**
```python
from agents.pizza_ordering_agent import PizzaOrderingAgent
agent = PizzaOrderingAgent()
result = agent.process_order("Order a large Pepperoni")
print(result)
```

**Scheduling Agent:**
```python
from agents.scheduling_agent import SchedulingAgent
agent = SchedulingAgent()
# Agent will receive messages automatically
```

## Next Steps

1. **Read the documentation:**
   - `README.md` - Overview
   - `docs/ARCHITECTURE.md` - System design
   - `docs/DESIGN_DECISIONS.md` - Design rationale

2. **Explore the code:**
   - `converter/openapi_to_mcp.py` - OpenAPI to MCP conversion
   - `agents/pizza_ordering_agent.py` - Order processing
   - `agents/scheduling_agent.py` - Delivery scheduling

3. **Try your own orders:**
   - Modify `demo.py` with different pizza orders
   - Test various natural language inputs

## Getting Help

If you encounter issues:
1. Check the error messages carefully
2. Verify all prerequisites are installed
3. Ensure the backend API is running
4. Check that your OpenAI API key is valid

Happy pizza ordering! 🍕

