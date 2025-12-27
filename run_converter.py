"""
Run the OpenAPI to MCP converter
"""

from converter.openapi_to_mcp import OpenAPIToMCPConverter
import os

def main():
    # Ensure output directory exists
    os.makedirs('mcp-server', exist_ok=True)
    
    # Convert OpenAPI to MCP
    converter = OpenAPIToMCPConverter('openapi/pizza_api.yaml')
    tools = converter.convert()
    print(f"✅ Generated {len(tools)} MCP tools")
    
    # Save tools JSON
    converter.save_tools_json('mcp-server/tools.json')
    print("✅ Saved tools.json")
    
    # Note: The MCP server is already manually created for reliability
    # Uncomment below if you want to regenerate it
    # converter.generate_mcp_server_code('mcp-server/server.js')
    # print("✅ Generated MCP server code")
    
    print("\n🎉 Conversion complete!")

if __name__ == '__main__':
    main()

