
from langchain_core.messages import HumanMessage
from src.agent import agent

question = "Which of my products are currently under warranty?"

print("\n--- USER QUESTION ---")
print(question)

result = agent.invoke({
    "messages": [
        HumanMessage(content=question)
    ]
})

print("\n--- RECALLX RESPONSE ---")
print(result["messages"][-1].content)

print("\n--- AGENT EXECUTION TRACE ---")

for message in result["messages"]:
    print(f"\n{message.type.upper()}:")

    if message.content:
        print(message.content)

    if getattr(message, "tool_calls", None):
        print("Tool calls:", message.tool_calls)
