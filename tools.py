import requests
import json 

from datetime import datetime

from Utilities.utilities import log
from rag import search
def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    res = requests.get(url,timeout = 10)
    res.raise_for_status()# if something goes wrong, raise an exception

    return res.text

def get_user_city():
    return "Bangalore" 

def web_search():
    return 0

def search_knowledge_base(query):
    results = search(query, top_k = 3)
    
    log(f"knowledge base search : {query}")
    for r in results : 
        log(f"      {r['score']:.2f} - {r['source']} # {r['chunk_id']}  ")
        
    blocks = []
    for r in results : 
        sourceFileName = r['source']
        chunkId = r['chunk_id']
        chunkText = r['text']
        
        header = f"[{sourceFileName} # {chunkId}]"
        block  = f"[{header}\n{chunkText}]"
        blocks.append(block)
        
    return "\n\n".join(blocks)
    

TOOLS = [
    {
        "type" : "function",  
        "function":{
            "name" : "get_current_time",
            "description":"Returns the current date & time as a formatted string.",
            "parameters":{
                "type": "object",
                "properties":{},
            }
        }
    },
    
    {
            "type" : "function",
            "function":{
                "name" : "get_city_weather",
                "description":"Returns the current weather of a given city.",
                "parameters":{
                    "type": "object",
                    "properties":{
                        "city" : {
                            "type":"string",
                            "description":"The name of the city."
                        },
                    },
                    "required":["city"]
                }
            }
        }   
    ,
    {
        "type": "function",
        "function": {
            "name": "get_user_city",
            "description": "Returns the city where the user lives. Use this when the user says 'my city', 'my Home', 'where I live' or 'my location' without naming the city.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description" : "Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident "
                            "reports and travel expense policies. Use it for any question about company policies or documents. "
                            "Returns the most relevant passages with their source.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The user's question, rewritten as a short, self-contained search query.",
                    }
                },
                "required": ["query"],
            },
        },
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time" : get_current_time,
    "get_city_weather" : get_city_weather,
    "get_user_city" : get_user_city,
    "search_knowledge_base": search_knowledge_base,
}

def run_tool(tool_call) : 
    func_name = tool_call.function.name
    func_args = {}
    
    try :
        func_args = json.loads(tool_call.function.arguments or "{}") # converting json to dict
        log(f" 🔧  {func_name} , ({func_args})")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = fn(**func_args) # **dictionary unpacking operator in Python
    except Exception as e:
        result = f"error while running {func_name} : {e} "
        
    log(f"      ⤷ {result}")
    return result