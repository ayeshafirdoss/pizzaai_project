"""
Mock Pizza Backend API
A simple FastAPI server that simulates a pizza ordering system
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid
import random

app = FastAPI(title="Pizza Ordering API", version="1.0.0")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock database
MENU_ITEMS = [
    {
        "id": 1,
        "name": "Margherita",
        "description": "Classic pizza with tomato sauce, mozzarella, and fresh basil",
        "price": 12.99,
        "size": "medium",
        "ingredients": ["tomato sauce", "mozzarella", "basil"]
    },
    {
        "id": 2,
        "name": "Pepperoni",
        "description": "Traditional pepperoni pizza with mozzarella",
        "price": 14.99,
        "size": "medium",
        "ingredients": ["tomato sauce", "mozzarella", "pepperoni"]
    },
    {
        "id": 3,
        "name": "Hawaiian",
        "description": "Pizza with ham and pineapple",
        "price": 15.99,
        "size": "medium",
        "ingredients": ["tomato sauce", "mozzarella", "ham", "pineapple"]
    },
    {
        "id": 4,
        "name": "Vegetarian",
        "description": "Loaded with fresh vegetables",
        "price": 13.99,
        "size": "medium",
        "ingredients": ["tomato sauce", "mozzarella", "bell peppers", "mushrooms", "olives"]
    },
    {
        "id": 5,
        "name": "Meat Lovers",
        "description": "Packed with pepperoni, sausage, and bacon",
        "price": 16.99,
        "size": "medium",
        "ingredients": ["tomato sauce", "mozzarella", "pepperoni", "sausage", "bacon"]
    }
]

# In-memory order storage
orders = {}

# Pydantic models
class OrderRequest(BaseModel):
    pizza_id: int
    size: str
    quantity: int = 1
    customer_name: str
    delivery_address: str
    special_instructions: Optional[str] = None

class OrderResponse(BaseModel):
    order_id: str
    pizza_name: str
    size: str
    quantity: int
    total_price: float
    status: str
    estimated_preparation_time: int
    customer_name: str
    delivery_address: str
    created_at: str

# API Endpoints

@app.get("/")
async def root():
    return {"message": "Pizza Ordering API", "version": "1.0.0"}

@app.get("/menu")
async def get_menu():
    """Get the complete pizza menu"""
    return {"items": MENU_ITEMS}

@app.get("/menu/{pizza_id}")
async def get_pizza_details(pizza_id: int):
    """Get details of a specific pizza"""
    pizza = next((item for item in MENU_ITEMS if item["id"] == pizza_id), None)
    if not pizza:
        raise HTTPException(status_code=404, detail="Pizza not found")
    return pizza

@app.post("/orders", response_model=OrderResponse)
async def place_order(order_request: OrderRequest):
    """Place a new pizza order"""
    # Find the pizza
    pizza = next((item for item in MENU_ITEMS if item["id"] == order_request.pizza_id), None)
    if not pizza:
        raise HTTPException(status_code=404, detail="Pizza not found")
    
    # Validate size
    if order_request.size not in ["small", "medium", "large"]:
        raise HTTPException(status_code=400, detail="Invalid size. Must be small, medium, or large")
    
    # Calculate price based on size
    size_multiplier = {"small": 0.8, "medium": 1.0, "large": 1.3}
    base_price = pizza["price"]
    total_price = base_price * size_multiplier[order_request.size] * order_request.quantity
    
    # Generate order ID
    order_id = str(uuid.uuid4())
    
    # Estimate preparation time (15-30 minutes)
    estimated_time = random.randint(15, 30)
    
    # Create order
    order = {
        "order_id": order_id,
        "pizza_name": pizza["name"],
        "size": order_request.size,
        "quantity": order_request.quantity,
        "total_price": round(total_price, 2),
        "status": "pending",
        "estimated_preparation_time": estimated_time,
        "customer_name": order_request.customer_name,
        "delivery_address": order_request.delivery_address,
        "created_at": datetime.now().isoformat()
    }
    
    orders[order_id] = order
    
    return order

@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str):
    """Get details of a specific order"""
    order = orders.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/orders/{order_id}/status")
async def get_order_status(order_id: str):
    """Get the current status of an order"""
    order = orders.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Simulate status progression (for demo purposes)
    statuses = ["pending", "preparing", "ready", "out_for_delivery", "delivered"]
    current_index = statuses.index(order["status"])
    
    # Randomly progress status (for demo)
    if random.random() < 0.3 and current_index < len(statuses) - 1:
        order["status"] = statuses[current_index + 1]
    
    return {
        "order_id": order_id,
        "status": order["status"],
        "estimated_time": order["estimated_preparation_time"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

