from langgraph.graph import StateGraph, END
from .state import AgentState
from langgraph.checkpoint.sqlite import SqliteSaver
from .nodes import analyst_node, coder_node, executor_node, critic_node

graph_builder = StateGraph(AgentState)

graph_builder.add_node("coder", coder_node)
graph_builder.add_node("executor", executor_node)
graph_builder.add_node("critic", critic_node)

graph_builder.set_entry_point("coder")

graph_builder.add_edge("coder", "executor")
graph_builder.add_edge("executor", "critic")

def route_after_critic(state: AgentState) -> str:
    decision = state.get("critic_decision", "reject")
    if decision == "approve":
        return "analyst"
    elif decision == "terminate":
        return END
    else:
        return "coder"

graph_builder.add_conditional_edges(
    "critic",
    route_after_critic,
    {
        "analyst": "analyst",
        "coder": "coder",
        END: END
    }
)

checkpointer = SqliteSaver.from_conn_string("archon.db")

graph = graph_builder.compile(
    checkpointer=checkpointer,
    interrupt_before=["analyst"]
)

def route_after_critic(state: AgentState) -> str:
    decision = state.get("critic_decision", "reject")
    if decision == "approve":
        return "analyst"
    elif decision == "terminate":
        return END
    else:
        return "coder"

graph_builder.add_conditional_edges(
    "critic",
    route_after_critic,
    {
        "analyst": "analyst",
        "coder": "coder",
        END: END
    }
)

checkpointer = SqliteSaver.from_conn_string("archon.db")

graph = graph_builder.compile(
    checkpointer=checkpointer,
    interrupt_before=["analyst"]
)

graph_builder.add_node("analyst", analyst_node)
graph_builder.add_edge("analyst", END)