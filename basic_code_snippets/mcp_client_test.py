import asyncio
from fastmcp import Client
from pathlib import Path

# SERVER_FILE = "mcp_servers/utilityServer.py" 

# SERVER_FILE = "mcp_servers/weatherServer.py" 
# SAMPLE_INPUTS = {"get_city_weather":{"city":"Delhi"}}

SERVER_FILE = "mcp_servers/knowledgeBase/knowledgeBaseServer.py" 
SAMPLE_INPUTS = {"search_knowledge_base": {"query": "How many days are given for maternity leave in our organisation ?"}}

def result_to_text(result):
    parts = []
    
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)
    return "\n".join(parts).strip()

async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools = await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tools\n")
        
        for tool in tools: 
            print("Tool          : ", tool.name)
            print("Description   : ", tool.description)
            print("Inputs        : ", tool.input_schema)
            
            result = await client.call_tool(tool.name, SAMPLE_INPUTS.get(tool.name,{}))
            print("Result        : ", result_to_text(result))
            print()
            
asyncio.run(main())