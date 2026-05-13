import asyncio
from app.agent.graph import graph_builder
from asyncio import graph

async def test():
    result = await graph.ainvoke({
        "user_request": "Show me the first 5 rows and column names",
        "csv_path": "test.csv",
        "max_iterations": 3
    }, config={"configurable": {"thread_id": "test-1"}})
    print(result)

asyncio.run(test())