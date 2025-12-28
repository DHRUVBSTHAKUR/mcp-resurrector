import os
from dotenv import load_dotenv
from typing import TypedDict, List, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import (
    HumanMessage, 
    BaseMessage, 
    ToolMessage, 
    AIMessage, 
    SystemMessage
)
from sandbox import Sandbox

# 1. Load Secrets
load_dotenv()
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("❌ GOOGLE_API_KEY missing! Check your .env file.")

# 2. Setup the Tools
box = Sandbox()
box.start_container()

def run_command(command: str):
    return box.execute(command)

def read_file(path: str):
    return box.execute(f"cat {path}")

def write_file(path: str, content: str):
    # Escape single quotes for bash safety
    safe_content = content.replace("'", "'\\''")
    cmd = f"cat <<EOF > {path}\n{content}\nEOF"
    return box.execute(cmd)

tools = [run_command, read_file, write_file]

# 3. Setup the AI
print("✨ Connecting to Gemini Flash (Latest)...")
llm = ChatGoogleGenerativeAI(
    model="gemini-flash-latest",
    temperature=0
).bind_tools(tools)

# 4. Define State with APPEND Behavior
# 'add_messages' ensures we keep the history instead of deleting it.
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    iterations: int

# --- HISTORY FIXER (Prevents "Contents Required" Crash) ---
def fix_chat_history(messages: List[BaseMessage]) -> List[BaseMessage]:
    """
    Scans history for AI messages with no content (tool calls) and 
    injects text so Google API doesn't crash.
    """
    fixed_messages = []
    for msg in messages:
        if isinstance(msg, AIMessage) and not msg.content:
            # Rebuild the message with filler text
            new_msg = AIMessage(
                content="I will execute the tool now.", 
                tool_calls=msg.tool_calls,
                id=msg.id,
                response_metadata=msg.response_metadata
            )
            fixed_messages.append(new_msg)
        else:
            fixed_messages.append(msg)
    return fixed_messages
# ----------------------------------------------------------

# 5. Define Nodes
def reason_node(state: AgentState):
    print("🧠 Agent is thinking... (Gemini)")
    
    # 1. Fix the history (add text to empty tool calls)
    safe_history = fix_chat_history(state["messages"])
    
    # 2. Invoke the LLM
    try:
        response = llm.invoke(safe_history)
        return {"messages": [response], "iterations": state["iterations"] + 1}
    except Exception as e:
        print(f"❌ Gemini Crash: {e}")
        # Return a dummy message to exit gracefully instead of hard crashing
        return {"messages": [AIMessage(content="I encountered a fatal error.")], "iterations": state["iterations"] + 1}

def action_node(state: AgentState):
    # Get the last message (which is the AI's tool call)
    last_message = state["messages"][-1]
    
    if not last_message.tool_calls:
        return {"messages": []}

    results = []
    print("🛠️  Agent is acting:")
    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        print(f"   - Calling {tool_name}...")
        
        output = "Error: Tool not found"
        if tool_name == "run_command":
            cmd = tool_args.get("command") or tool_args.get("cmd")
            if cmd: output = run_command(cmd)
        elif tool_name == "read_file":
            path = tool_args.get("path") or tool_args.get("filename")
            if path: output = read_file(path)
        elif tool_name == "write_file":
            path = tool_args.get("path")
            content = tool_args.get("content")
            if path and content: output = write_file(path, content)
        
        # Safety Net: Ensure tool output is never empty
        if not output or not str(output).strip():
            output = f"Command '{tool_name}' executed successfully (No output returned)."

        results.append(ToolMessage(
            tool_call_id=tool_call["id"],
            name=tool_name,
            content=str(output)
        ))
    
    return {"messages": results}

def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    
    if state["iterations"] > 8:
        print("🛑 Max iterations reached.")
        return END
        
    # If the last thing was a ToolMessage, we go back to 'reason'
    # If the last thing was an AIMessage with tool_calls, we go to 'action'
    if isinstance(last_message, ToolMessage):
        return "reason"
    if last_message.tool_calls:
        return "action"
    return END

# 6. Build Graph
workflow = StateGraph(AgentState)
workflow.add_node("reason", reason_node)
workflow.add_node("action", action_node)
workflow.set_entry_point("reason")
workflow.add_conditional_edges("reason", should_continue)
workflow.add_edge("action", "reason")
app = workflow.compile()

# --- The Test ---
if __name__ == "__main__":
    print("🚀 Starting The Resurrector (Memory Fixed)...")
    
    # Setup
    box.execute("echo 'print(\"Hello World\"' > broken.py")
    print("❌ Created broken.py")
    
    prompt = """
    I have a file named 'broken.py'.
    1. Run it using 'python3' to see the error.
    2. Read the file.
    3. Fix the code.
    4. Run it again to verify.
    """
    
    try:
        app.invoke({
            "messages": [HumanMessage(content=prompt)],
            "iterations": 0
        })
        print("✅ Mission Complete.")
    except Exception as e:
        print(f"❌ Fatal Error: {e}")
    finally:
        box.teardown()