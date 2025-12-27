# Architecture Documentation

## System Overview

This project implements a complete system for transforming OpenAPI specifications into MCP (Model Context Protocol) servers and enabling AI agents to interact with pizza ordering services.

## Architecture Diagram

```
┌─────────────┐
│   User      │
└──────┬──────┘
       │ Natural Language
       ▼
┌─────────────────────────┐
│ Pizza Ordering Agent     │
│ (LLM + MCP Client)       │
└──────┬───────────────────┘
       │ A2A Protocol
       ▼
┌─────────────────────────┐
│ Scheduling Agent        │
│ (Calendar Integration)  │
└─────────────────────────┘

       │
       ▼
┌─────────────────────────┐
│ MCP Server              │
│ (Generated from OpenAPI)│
└──────┬───────────────────┘
       │ HTTP/REST
       ▼
┌─────────────────────────┐
│ Pizza Backend API       │
│ (FastAPI Mock Server)   │
└─────────────────────────┘
```

## Components

### 1. OpenAPI Specification (`openapi/pizza_api.yaml`)

Defines the pizza ordering API with endpoints for:
- Menu retrieval
- Order placement
- Order status tracking

**Key Endpoints:**
- `GET /menu` - Get all available pizzas
- `GET /menu/{pizza_id}` - Get specific pizza details
- `POST /orders` - Place a new order
- `GET /orders/{order_id}` - Get order details
- `GET /orders/{order_id}/status` - Get order status

### 2. OpenAPI to MCP Converter (`converter/openapi_to_mcp.py`)

**Purpose:** Automatically transforms OpenAPI specifications into MCP server implementations.

**Key Features:**
- Parses OpenAPI YAML files
- Converts endpoints to MCP tools
- Maps parameters and request bodies
- Generates MCP server JavaScript code
- Handles schema references and validation

**Conversion Process:**
1. Load OpenAPI specification
2. Extract paths and operations
3. Convert each operation to MCP tool
4. Map parameters to input schemas
5. Generate MCP server code

### 3. MCP Server (`mcp-server/server.js`)

**Purpose:** Provides MCP-compliant interface to pizza ordering API.

**Implementation:**
- Uses `@modelcontextprotocol/sdk` for MCP protocol
- Exposes tools for each API endpoint
- Handles tool calls and converts to HTTP requests
- Returns structured responses

**Tools Exposed:**
- `getMenu` - List all pizzas
- `getPizzaDetails` - Get pizza information
- `placeOrder` - Create new order
- `getOrder` - Retrieve order details
- `getOrderStatus` - Check order status

### 4. Pizza Backend API (`backend/pizza_api.py`)

**Purpose:** Mock REST API server simulating pizza ordering system.

**Technology:** FastAPI (Python)

**Features:**
- In-memory data storage
- Menu management
- Order processing
- Status tracking
- Simulated preparation times

### 5. Pizza Ordering Agent (`agents/pizza_ordering_agent.py`)

**Purpose:** AI agent that processes natural language pizza orders.

**Capabilities:**
- Natural language understanding (via LLM)
- Order information extraction
- Menu lookup and pizza matching
- Order placement via MCP
- Status checking

**Workflow:**
1. Receive natural language order
2. Extract order details using LLM
3. Match pizza name to menu
4. Place order via MCP client
5. Send notification to scheduling agent

### 6. Scheduling Agent (`agents/scheduling_agent.py`)

**Purpose:** Coordinates delivery scheduling and calendar management.

**Capabilities:**
- Receives order notifications
- Calculates delivery times
- Creates calendar events
- Generates reminders
- Suggests optimal delivery times

**Integration:**
- Listens to A2A message bus
- Processes order placement events
- Schedules deliveries
- Sends confirmations back

### 7. A2A Communication (`agents/a2a_communication.py`)

**Purpose:** Enables agent-to-agent communication.

**Implementation:**
- Message bus pattern
- Thread-safe message queue
- Pub/sub mechanism
- Asynchronous message processing

**Message Types:**
- `order_placed` - Order successfully created
- `delivery_scheduled` - Delivery time scheduled
- `status_update` - Order status changed

## Data Flow

### Order Placement Flow

1. **User Input:** "I'd like to order a large Margherita pizza"
2. **Ordering Agent:**
   - Extracts order details using LLM
   - Looks up pizza in menu
   - Places order via MCP client
3. **MCP Server:**
   - Receives tool call
   - Converts to HTTP request
   - Calls backend API
4. **Backend API:**
   - Creates order
   - Returns order details
5. **Ordering Agent:**
   - Receives order confirmation
   - Sends message to scheduling agent
6. **Scheduling Agent:**
   - Receives order notification
   - Calculates delivery time
   - Creates calendar event
   - Sends confirmation back

## Design Decisions

### Why MCP?

MCP (Model Context Protocol) provides a standardized way for AI agents to interact with external systems. It offers:
- Tool discovery
- Structured input/output
- Error handling
- Protocol compliance

### Why A2A Communication?

Agent-to-agent communication enables:
- Decoupled architecture
- Scalability
- Specialized agent roles
- Coordinated workflows

### Why OpenAPI to MCP Conversion?

Automated conversion:
- Reduces manual work
- Ensures consistency
- Scales to multiple APIs
- Maintains API contract

## Security Considerations

1. **API Keys:** Stored in environment variables
2. **Input Validation:** Handled by OpenAPI schemas
3. **Error Handling:** Comprehensive try-catch blocks
4. **Data Sanitization:** LLM responses validated

## Scalability

- **Horizontal Scaling:** Agents can run independently
- **Message Queue:** Handles concurrent messages
- **Stateless Design:** Backend API is stateless
- **Caching:** Menu data could be cached

## Future Enhancements

1. **Persistent Storage:** Replace in-memory storage with database
2. **Authentication:** Add API authentication
3. **Rate Limiting:** Implement request throttling
4. **Monitoring:** Add logging and metrics
5. **Testing:** Comprehensive test suite
6. **Deployment:** Docker containers and orchestration

## Technology Stack

- **Python 3.9+:** Backend and agents
- **Node.js 18+:** MCP server
- **FastAPI:** REST API framework
- **OpenAI API:** LLM integration
- **OpenAPI 3.0:** API specification
- **MCP SDK:** Protocol implementation

