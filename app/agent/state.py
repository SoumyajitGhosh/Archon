from typing import Any, Literal
from typing_extensions import TypedDict

class AgentState(TypedDict):
    user_request: str
    csv_path: str
    coder_code: str
    coder_result: str
    coder_error: str
    critic_decision: Literal["approve", "reject", "terminate"]
    critic_feedback: str
    final_report: str
    iterations: int
    max_iterations: int