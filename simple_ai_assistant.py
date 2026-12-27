# standard library imports
import os
import atexit
from types import SimpleNamespace

# Third-party imports
from openai import OpenAI 
from dotenv import load_dotenv

# Local modules
import  mcp_client
from tools import TOOLS as LOCAL_TOOLS, run_tool as run_local_tool
from Utilities.utilities import log
from memory import list_chats, load_chat, save_chat


load_dotenv()

client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY")
)


mcp_client.start()  #start the mcp server
atexit.register(mcp_client.stop) # stop when program end

TOOLS  = LOCAL_TOOLS + mcp_client.TOOLS

messages = []
# safety limit for chaining
MAX_STEPS = 5
SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are a helpful, humble assistant for Zorvex Technologies employees. "
        "Answer general questions (programming, science, advice) from your own knowledge. "
        "Use get_current_time, get_city_weather and get_user_city only for the current time, the weather, or the user's city. "
        "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
        "you MUST first call search_knowledge_base. "
        "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
        "After the answer, cite the source like (leave_policy.txt #3). "
        "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
        "Keep answers under 100 words."
    ),
}

messages = [SYSTEM_MESSAGE]
chat_file_path = None # current chat file path

def stream_chat(history):
    stream = client.chat.completions.create(
        model = os.getenv("MODEL"),
        messages = history,
        tools = TOOLS,
        stream=True,
    )
    full_response = ""
    calls = {}
    label_printed = False
    
    # Stream started
    try:
        for chunk in stream  :
            if not chunk.choices : 
                continue
            
            delta = chunk.choices[0].delta
            #1, Content streaming : do we have message (content) from the LLM
            if delta.content : 
                if not label_printed : 
                    print("🤖 : ", end="", flush=True)
                    label_printed = True
                    
                print(delta.content, end="", flush=True)
                full_response += delta.content
            #2. Tool calls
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
    except KeyboardInterrupt : 
        print("\n {Response stopped by you}")
        calls={} # clean the tool call
                    
    if label_printed : 
        print()  # move to the next line after assistant response
    calls_list = []
    for key in sorted(calls): 
        calls_list.append(calls[key])
    
    return full_response,calls_list

# behave like router, decides where a tool call goes -> Local Tool or MCP Tool
def run_tool(tool_call):
    if tool_call.function.name in mcp_client.NAMES:
        return mcp_client.run_tool(tool_call)
    else :
        return run_local_tool(tool_call)
    
def build_tool_calls_payload(tool_calls):
    """
    converts our collected tool calls into the dict format
    that the API expects inside an assistant message.
    """
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id" : tool_call.id,
            "type":"function",
            "function":{
                "name": tool_call.function.name,
                "arguments":tool_call.function.arguments,
            },
        }
        payload.append(tool_call_dict)
    return payload

# print the saved chat as a numbered list
def show_chats(chats):
    chat_number = 1
    for chat in chats :
        title = chat["title"]
        count = chat["count"]
        updated = chat["updated"]
        
        print(f"{chat_number}, {title} - {count} messages (Last updated : {updated})")
        chat_number +=1
        
# before  starting the chat, offer the user to resume the last message 
existing_chats = list_chats()
if existing_chats : 
    last_chat = existing_chats[0]
    answer = input(f"Continue your last chat \"{last_chat['title']}\"?(Y/N)")
    
    if answer == "Y":
        data = load_chat(last_chat["path"])
        if data is not None : 
            messages = [SYSTEM_MESSAGE] + data["messages"]
            chat_file_path = last_chat["path"]
            print(f"Resumed : {last_chat["title"]} ({len(data["messages"])} messages)")
    
# chat loop
while True:
    user_input = input("\n👤: ")
    
    if(user_input.lower() in ["exit","quit","bye","goodbye"]):
        break
    # now user can also give commands like /new, /chats, /resume, 
    
    command  = user_input.strip().lower() 
    if command == "/new" : 
        messages = [SYSTEM_MESSAGE]
        chat_file_path = None 
        print("Startede a new chat, The old one is still saved")
        continue
    
    elif command == "/chats" : 
        chats = list_chats()
        if chats : 
            show_chats(chats)
        else : 
            print("no saved chats yet.")
        continue
        
    elif command == "/resume" : 
        chats = list_chats()
        if not chats :
            print("No chats to resume.")
            continue 
        
        show_chats(chats)
        
        choice  = int(input("Enter chat number to resume (Press Enter to cancle) : "))
        choice = choice.strip()
        
        if not choice.isDigit() or not(1<= int(choice) <= len(chats)):
            print("Canclelled, Invalid choice")
            continue
        
        picked_chat = chats[int(choice)-1]
        data  = load_chat(picked_chat["path"])
        if data is None: 
            print("That chat could not be loaded")
            continue 
        
        messages = [SYSTEM_MESSAGE] + data["messages"]
        chat_file_path = picked_chat["path"]
        print(f"Resumed : {picked_chat['title']} ({len(data['messages'])} messages)")
        
        continue
        
             
        
        
    messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )
    
    # chained tool calling
    for step in range(MAX_STEPS):
        full_response, tool_calls = stream_chat(messages)
        
        # msg = response.choices[0].message
        
        if not tool_calls: 
            break
        
        log(f"Step : {step+1} : model requested : {len(tool_calls)} tools calls")
        
        messages.append({
            "role": "assistant",
            "content":full_response,
            "tool_calls": build_tool_calls_payload(tool_calls)
        })
        
        for tool_call in tool_calls : 
            result = run_tool(tool_call)
            messages.append({
                "role" : "tool",
                "tool_call_id": tool_call.id,
                "content" : str(result),
            })
    
    else : # in py, else after a for loop runs only if the loop finishes normally
        # Ran out of steps : the model never gave the final answer
        fallback = "Sorry, I could not finish this within the step limit"
        messages.append({
            "role": "assistant",
            "content":fallback,
        })
        print(" 🤖 : "+ fallback)
        chat_file_path = save_chat(chat_file_path, messages[1:]) #starting from 1 not saving s/m prompt here
        continue
    
    messages.append({
        "role":"assistant",
        "content":full_response
    })
    chat_file_path = save_chat(chat_file_path, messages[1:]) 