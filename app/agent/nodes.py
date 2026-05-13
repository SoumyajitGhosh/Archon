import subprocess
import tempfile
import os
import json
from langchain_openai import ChatOpenAI
from .state import AgentState

llm = ChatOpenAI(api_key=os.getenv("OPENAI_API_KEY"), model="gpt-4o-mini", temperature=0.2)

async def coder_node(state: AgentState) -> dict:
    prompt = f"""
You are a data analyst. The user wants: {state['user_request']}
A CSV file is available at: {state['csv_path']}

Write Python code using pandas to fulfil the request.
- Load the CSV using pd.read_csv()
- Print a summary of findings at the end
- Return only the code, nothing else. No markdown fences.
"""
    response = await llm.ainvoke(prompt)
    return {
        "coder_code": response.content,
        "iterations": state.get("iterations", 0) + 1
    }


async def executor_node(state: AgentState) -> dict:
    code = state.get("coder_code", "")

    if not code:
        return {"coder_error": "No code to execute", "coder_result": ""}

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code)
        tmp_path = f.name

    try:
        result = subprocess.run(
            ["python", tmp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            return {"coder_result": result.stdout, "coder_error": ""}
        else:
            return {"coder_result": "", "coder_error": result.stderr}
    except subprocess.TimeoutExpired:
        return {"coder_result": "", "coder_error": "Execution timed out after 30 seconds"}
    finally:
        os.unlink(tmp_path)


async def critic_node(state: AgentState) -> dict:
    prompt = f"""
You are a strict data critic. The user wanted: {state['user_request']}

The code generated was:
{state.get('coder_code', 'No code generated')}

Execution result:
{state.get('coder_result', 'No result')}

Execution error:
{state.get('coder_error', 'No error')}

Current iteration: {state.get('iterations', 0)} of {state.get('max_iterations', 7)}.
If iterations >= max_iterations, you MUST return terminate.
If there is an error or the result does not fulfil the request, return reject.
If the result is correct and complete, return approve.

Return ONLY valid JSON, no markdown:
{{"decision": "approve" | "reject" | "terminate", "feedback": "your feedback here"}}
"""
    response = await llm.ainvoke(prompt)
    try:
        parsed = json.loads(response.content)
        return {
            "critic_decision": parsed.get("decision", "reject"),
            "critic_feedback": parsed.get("feedback", "")
        }
    except json.JSONDecodeError:
        return {
            "critic_decision": "reject",
            "critic_feedback": response.content
        }
        
async def analyst_node(state: AgentState) -> dict:
    return {"final_report": "Analyst not implemented yet"}