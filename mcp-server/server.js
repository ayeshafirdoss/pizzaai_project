// MCP Server for Pizza Ordering System
// Generated from OpenAPI specification using converter

const { Server } = require('@modelcontextprotocol/sdk/server/index.js');
const { StdioServerTransport } = require('@modelcontextprotocol/sdk/server/stdio.js');
const axios = require('axios');
require('dotenv').config();

const API_BASE_URL = process.env.PIZZA_API_URL || 'http://localhost:8000';

// Tool definitions
const TOOLS = [
  {
    name: 'getMenu',
    description: 'Get the complete menu of available pizzas',
    inputSchema: {
      type: 'object',
      properties: {},
      required: []
    }
  },
  {
    name: 'getPizzaDetails',
    description: 'Get detailed information about a specific pizza',
    inputSchema: {
      type: 'object',
      properties: {
        pizza_id: {
          type: 'number',
          description: 'The ID of the pizza'
        }
      },
      required: ['pizza_id']
    }
  },
  {
    name: 'placeOrder',
    description: 'Create a new pizza order',
    inputSchema: {
      type: 'object',
      properties: {
        pizza_id: {
          type: 'number',
          description: 'ID of the pizza to order'
        },
        size: {
          type: 'string',
          enum: ['small', 'medium', 'large'],
          description: 'Size of the pizza'
        },
        quantity: {
          type: 'number',
          description: 'Number of pizzas',
          default: 1
        },
        customer_name: {
          type: 'string',
          description: 'Name of the customer'
        },
        delivery_address: {
          type: 'string',
          description: 'Delivery address'
        },
        special_instructions: {
          type: 'string',
          description: 'Special instructions for the order'
        }
      },
      required: ['pizza_id', 'size', 'customer_name', 'delivery_address']
    }
  },
  {
    name: 'getOrder',
    description: 'Retrieve details of a specific order',
    inputSchema: {
      type: 'object',
      properties: {
        order_id: {
          type: 'string',
          description: 'The ID of the order'
        }
      },
      required: ['order_id']
    }
  },
  {
    name: 'getOrderStatus',
    description: 'Get the current status of an order',
    inputSchema: {
      type: 'object',
      properties: {
        order_id: {
          type: 'string',
          description: 'The ID of the order'
        }
      },
      required: ['order_id']
    }
  }
];

// Endpoint mapping
const ENDPOINT_MAP = {
  'getMenu': { method: 'GET', path: '/menu' },
  'getPizzaDetails': { method: 'GET', path: '/menu/{pizza_id}' },
  'placeOrder': { method: 'POST', path: '/orders' },
  'getOrder': { method: 'GET', path: '/orders/{order_id}' },
  'getOrderStatus': { method: 'GET', path: '/orders/{order_id}/status' }
};

class PizzaMCPServer {
  constructor() {
    this.server = new Server(
      {
        name: 'pizza-ordering-mcp',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );
    
    this.setupTools();
    this.setupHandlers();
  }
  
  setupTools() {
    this.server.setRequestHandler('tools/list', async () => ({
      tools: TOOLS.map(tool => ({
        name: tool.name,
        description: tool.description,
        inputSchema: tool.inputSchema
      }))
    }));
  }
  
  setupHandlers() {
    this.server.setRequestHandler('tools/call', async (request) => {
      const { name, arguments: args } = request.params;
      
      try {
        return await this.callAPI(name, args || {});
      } catch (error) {
        return {
          content: [{
            type: 'text',
            text: `Error: ${error.message}`
          }],
          isError: true
        };
      }
    });
  }
  
  async callAPI(toolName, args) {
    const endpoint = ENDPOINT_MAP[toolName];
    if (!endpoint) {
      throw new Error(`Endpoint not found for tool: ${toolName}`);
    }
    
    let url = `${API_BASE_URL}${endpoint.path}`;
    const config = {
      method: endpoint.method,
      url: url,
    };
    
    // Replace path parameters
    if (args) {
      for (const [key, value] of Object.entries(args)) {
        url = url.replace(`{${key}}`, value);
        url = url.replace(`{${key}}`, value);
      }
      config.url = url;
      
      // For POST/PUT requests, send body
      if (['POST', 'PUT', 'PATCH'].includes(endpoint.method)) {
        config.data = args;
      } else {
        // For GET requests, add path params and query params
        // Replace path parameters in URL
        let finalUrl = endpoint.path;
        const pathParams = {};
        const queryParams = {};
        
        for (const [key, value] of Object.entries(args)) {
          if (finalUrl.includes(`{${key}}`)) {
            finalUrl = finalUrl.replace(`{${key}}`, value);
            pathParams[key] = value;
          } else {
            queryParams[key] = value;
          }
        }
        
        config.url = `${API_BASE_URL}${finalUrl}`;
        if (Object.keys(queryParams).length > 0) {
          config.params = queryParams;
        }
      }
    }
    
    const response = await axios(config);
    return {
      content: [{
        type: 'text',
        text: JSON.stringify(response.data, null, 2)
      }]
    };
  }
}

// Start server
const server = new PizzaMCPServer();
const transport = new StdioServerTransport();
server.server.connect(transport);
console.error('Pizza MCP Server running on stdio');

