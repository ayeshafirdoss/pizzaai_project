"""
OpenAPI to MCP Server Converter
Automatically generates MCP server code from OpenAPI specifications
"""

import yaml
import json
from typing import Dict, List, Any
from pathlib import Path


class OpenAPIToMCPConverter:
    """Converts OpenAPI specifications to MCP server implementations"""
    
    def __init__(self, openapi_spec_path: str):
        self.spec_path = openapi_spec_path
        self.spec = self._load_spec()
        self.tools = []
        
    def _load_spec(self) -> Dict[str, Any]:
        """Load OpenAPI specification from file"""
        with open(self.spec_path, 'r') as f:
            return yaml.safe_load(f)
    
    def _convert_parameter(self, param: Dict[str, Any]) -> Dict[str, Any]:
        """Convert OpenAPI parameter to MCP tool parameter"""
        param_schema = param.get('schema', {})
        param_type = param_schema.get('type', 'string')
        
        # Map OpenAPI types to JSON Schema types
        type_mapping = {
            'integer': 'number',
            'number': 'number',
            'string': 'string',
            'boolean': 'boolean',
            'array': 'array',
            'object': 'object'
        }
        
        mcp_param = {
            'type': type_mapping.get(param_type, 'string'),
            'description': param.get('description', '')
        }
        
        # Handle enums
        if 'enum' in param_schema:
            mcp_param['enum'] = param_schema['enum']
        
        # Handle required fields
        if param.get('required', False):
            mcp_param['required'] = True
        
        # Handle default values
        if 'default' in param_schema:
            mcp_param['default'] = param_schema['default']
        
        return mcp_param
    
    def _convert_request_body(self, request_body: Dict[str, Any]) -> Dict[str, Any]:
        """Convert OpenAPI request body to MCP tool parameters"""
        content = request_body.get('content', {})
        json_content = content.get('application/json', {})
        schema = json_content.get('schema', {})
        
        if '$ref' in schema:
            # Resolve reference (e.g., #/components/schemas/OrderRequest)
            ref_path = schema['$ref'].split('/')
            schema = self.spec
            for part in ref_path[1:]:  # Skip '#'
                if part:  # Skip empty strings
                    schema = schema.get(part, {})
        
        properties = schema.get('properties', {})
        required = schema.get('required', [])
        
        params = {}
        for prop_name, prop_schema in properties.items():
            prop_type = prop_schema.get('type', 'string')
            type_mapping = {
                'integer': 'number',
                'number': 'number',
                'string': 'string',
                'boolean': 'boolean',
                'array': 'array',
                'object': 'object'
            }
            
            params[prop_name] = {
                'type': type_mapping.get(prop_type, 'string'),
                'description': prop_schema.get('description', '')
            }
            
            if 'enum' in prop_schema:
                params[prop_name]['enum'] = prop_schema['enum']
            
            if prop_name in required:
                params[prop_name]['required'] = True
        
        return params
    
    def _convert_path_to_tool(self, path: str, method: str, operation: Dict[str, Any]) -> Dict[str, Any]:
        """Convert an OpenAPI path operation to an MCP tool definition"""
        operation_id = operation.get('operationId', f'{method}_{path.replace("/", "_")}')
        summary = operation.get('summary', operation_id)
        description = operation.get('description', summary)
        
        # Build tool name from operation
        tool_name = operation_id
        
        # Collect parameters
        input_schema = {
            'type': 'object',
            'properties': {},
            'required': []
        }
        
        # Add path parameters
        for param in operation.get('parameters', []):
            if param.get('in') == 'path':
                param_name = param.get('name')
                input_schema['properties'][param_name] = self._convert_parameter(param)
                if param.get('required', False):
                    input_schema['required'].append(param_name)
        
        # Add query parameters
        for param in operation.get('parameters', []):
            if param.get('in') == 'query':
                param_name = param.get('name')
                input_schema['properties'][param_name] = self._convert_parameter(param)
                if param.get('required', False):
                    input_schema['required'].append(param_name)
        
        # Add request body parameters
        if 'requestBody' in operation:
            body_params = self._convert_request_body(operation['requestBody'])
            input_schema['properties'].update(body_params)
            # Add required fields from request body
            request_body_schema = operation['requestBody'].get('content', {}).get('application/json', {}).get('schema', {})
            if '$ref' in request_body_schema:
                ref_path = request_body_schema['$ref'].split('/')
                schema = self.spec
                for part in ref_path[1:]:
                    if part:  # Skip empty strings
                        schema = schema.get(part, {})
                request_body_schema = schema
            
            required_fields = request_body_schema.get('required', [])
            for field in required_fields:
                if field not in input_schema['required']:
                    input_schema['required'].append(field)
        
        tool = {
            'name': tool_name,
            'description': description,
            'inputSchema': input_schema
        }
        
        return tool
    
    def convert(self) -> List[Dict[str, Any]]:
        """Convert entire OpenAPI spec to MCP tools"""
        tools = []
        paths = self.spec.get('paths', {})
        
        for path, path_item in paths.items():
            for method in ['get', 'post', 'put', 'delete', 'patch']:
                if method in path_item:
                    operation = path_item[method]
                    tool = self._convert_path_to_tool(path, method, operation)
                    tools.append(tool)
        
        self.tools = tools
        return tools
    
    def generate_mcp_server_code(self, output_path: str):
        """Generate MCP server JavaScript code"""
        tools_json = json.dumps(self.tools, indent=2)
        
        # Build endpoint mapping
        endpoint_map = {}
        paths = self.spec.get('paths', {})
        for path, path_item in paths.items():
            for method in ['get', 'post', 'put', 'delete', 'patch']:
                if method in path_item:
                    operation_id = path_item[method].get('operationId', '')
                    endpoint_map[operation_id] = {
                        'method': method.upper(),
                        'path': path
                    }
        
        endpoint_map_json = json.dumps(endpoint_map, indent=6)
        
        server_code = f"""// MCP Server for Pizza Ordering System
// Generated from OpenAPI specification: {self.spec_path}

const {{ Server }} = require('@modelcontextprotocol/sdk/server/index.js');
const {{ StdioServerTransport }} = require('@modelcontextprotocol/sdk/server/stdio.js');
const axios = require('axios');
require('dotenv').config();

const API_BASE_URL = process.env.PIZZA_API_URL || 'http://localhost:8000';

const TOOLS = {tools_json};

const ENDPOINT_MAP = {endpoint_map_json};

class PizzaMCPServer {{
  constructor() {{
    this.server = new Server(
      {{
        name: 'pizza-ordering-mcp',
        version: '1.0.0',
      }},
      {{
        capabilities: {{
          tools: {{}},
        }},
      }}
    );
    
    this.setupTools();
    this.setupHandlers();
  }}
  
  setupTools() {{
    this.server.setRequestHandler('tools/list', async () => ({{
      tools: TOOLS.map(tool => ({{
        name: tool.name,
        description: tool.description,
        inputSchema: tool.inputSchema
      }}))
    }}));
  }}
  
  setupHandlers() {{
    this.server.setRequestHandler('tools/call', async (request) => {{
      const {{ name, arguments: args }} = request.params;
      const tool = TOOLS.find(t => t.name === name);
      
      if (!tool) {{
        throw new Error(`Tool ${{name}} not found`);
      }}
      
      return await this.callAPI(name, args);
    }});
  }}
  
  async callAPI(toolName, args) {{
    try {{
      const endpoint = ENDPOINT_MAP[toolName];
      if (!endpoint) {{
        throw new Error(`Endpoint not found for tool: ${{toolName}}`);
      }}
      
      let url = `${{API_BASE_URL}}${{endpoint.path}}`;
      const config = {{
        method: endpoint.method,
        url: url,
      }};
      
      // Replace path parameters
      if (args) {{
        for (const [key, value] of Object.entries(args)) {{
          url = url.replace(`${{${{key}}}}`, value);
        }}
        config.url = url;
        
        // For POST/PUT requests, send body
        if (['POST', 'PUT', 'PATCH'].includes(endpoint.method)) {{
          config.data = args;
        }} else {{
          // For GET requests, add as query params
          config.params = args;
        }}
      }}
      
      const response = await axios(config);
      return {{
        content: [{{
          type: 'text',
          text: JSON.stringify(response.data, null, 2)
        }}]
      }};
    }} catch (error) {{
      return {{
        content: [{{
          type: 'text',
          text: `Error: ${{error.message}}`
        }}],
        isError: true
      }};
    }}
  }}
}}

// Start server
const server = new PizzaMCPServer();
const transport = new StdioServerTransport();
server.server.connect(transport);
console.error('Pizza MCP Server running on stdio');
"""
        
        with open(output_path, 'w') as f:
            f.write(server_code)
        
        return output_path
    
    def save_tools_json(self, output_path: str):
        """Save tools definition as JSON"""
        with open(output_path, 'w') as f:
            json.dump(self.tools, f, indent=2)


if __name__ == '__main__':
    converter = OpenAPIToMCPConverter('openapi/pizza_api.yaml')
    tools = converter.convert()
    print(f"Generated {len(tools)} MCP tools")
    
    # Save tools JSON
    converter.save_tools_json('mcp-server/tools.json')
    
    # Generate server code
    converter.generate_mcp_server_code('mcp-server/server.js')
    print("MCP server code generated successfully!")

