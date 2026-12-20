import os

from openai import OpenAI
from dotenv import load_dotenv
from types import SimpleNamespace

from tools import  TOOLS, run_tool

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

stream = client.chat.completions.create(
    model= os.getenv("MODEL"),
    messages=[{
        "role": "user",
        "content": (
            "Tell me the weather of pune & weather of Delhi , Chhindwara, Mumbai, Noida, Shimla, Nagpur, Bhopal, Hydrabad, Narmadapuram, ."
        ),
    }],
    tools= TOOLS,
    stream=True,   
)

calls = {} # index -> tool call being bulit

for chunk in stream: 
    if not chunk.choices:     #some servers send chunks with no choices
        continue
    delta = chunk.choices[0].delta
    
    for tc in (delta.tool_calls or []) :
        obj = calls.setdefault(
            tc.index,
            SimpleNamespace(id = None, function= SimpleNamespace(name="", arguments = "")),
        )
        if tc.id : 
            obj.id = tc.id
        if tc.function and tc.function.name : 
            obj.function.name += tc.function.name
        if tc.function and tc.function.arguments : 
            obj.function.arguments += tc.function.arguments
calls_list = []
for key in sorted(calls): 
    calls_list.append(calls[key])
    
    run_tool(calls[key])
