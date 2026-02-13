from typing import TypedDict, Optional 
import subprocess
from langchain_groq import ChatGroq
import os 
import re
from langgraph.graph import StateGraph, END, START
from dotenv import load_dotenv
from langchain_community.tools.tavily_search import TavilySearchResults 


load_dotenv()

class AgentState(TypedDict):
    target_file: str 
    error_log: Optional[str]
    proposed_code: Optional[str]
    doc_context: Optional[str]
    iterations: int 

search_tool = TavilySearchResults(k=2)

def librarian_node(state: AgentState):
    print("Librarian: Searching for latest documentation ...")
    query_prompt = f"Given this error: {state['error_log']}, what is exact search query to find the latest official documentation fix? Return only the query."
    query = model.invoke(query_prompt).content
    search_results = search_tool.invoke({"query": query})

    return {"docs_context": str(search_results)}

def sre_node(state : AgentState):
    print(f"--- SRE: Testing {state['target_file']} ---")
    result = subprocess.run(
        f"python {state['target_file']}",
        shell=True, capture_output=True, text=True
    )

    if result.returncode == 0:
        print("--- SRE: Your file looks healthy! ---")
        return {"error_log": None} 
    else:
        print("--- SRE: Bug Detected! ---")
        return {"error_log": result.stderr}

model = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

def developer_node(state: AgentState):
    print("--- DEVELOPER: Writing a fix... ---")

    with open(state['target_file'], 'r') as f:
        original_code = f.read()
    
    prompt = f"""
    You are an Expert Python Developer.
    File: {state['target_file']}
    Current Code:
    {original_code}

    The SRE found this error:
    {state['error_log']}

    Provide the FULL corrected code inside triple backticks (```python ... ```).
"""
    response = model.invoke(prompt)

    code_match = re.search(r"```python\n(.*?)\n```", response.content, re.DOTALL)
    new_code = code_match.group(1) if code_match else original_code  

    with open(state['target_file'], 'w') as f:
        f.write(new_code)
    
    return {"Proposed_code": new_code, "iteration": state['iterations']+1}

def route_decision(state: AgentState):
    if state['error_log'] is None:
        return 'end'
    elif state['iterations'] >=5:
        print('--- SYSTEM: Max retries reached. Stopping ---')
        return 'end'
    else:
        return 'librarian'


workflow = StateGraph(AgentState)
workflow.add_node("sre", sre_node)
workflow.add_node('librarian', librarian_node)
workflow.add_node('developer', developer_node)

workflow.add_edge(START, 'sre') # always start with a test 

workflow.add_conditional_edges(
    'sre', 
    route_decision,
    {
        'librarian': 'librarian',
        'end': END
    } 
)
workflow.add_edge('librarian', 'developer')
workflow.add_edge('developer', 'sre')

app = workflow.compile()

if __name__ == "__main__":
    app.invoke({"target_file": "broken_app.py", "iterations": 0})