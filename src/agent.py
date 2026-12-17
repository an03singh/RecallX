import os
import sqlite3

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from src.database import DB_PATH
from src.warranty_checker import investigate_warranty

load_dotenv()


# TOOL 1: Search for a purchase in SQLite
@tool
def search_purchases(product_name: str):
    """Search the purchase database using a product name.
    Use this before investigating a specific product's warranty."""

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, product_name, seller, purchase_date,
               purchase_price, warranty_months
        FROM purchases
        WHERE LOWER(product_name) LIKE LOWER(?)
    """, (f"%{product_name}%",))

    results = cursor.fetchall()
    connection.close()

    if not results:
        return {"message": "No matching purchases found."}

    return [
        {
            "id": row[0],
            "product_name": row[1],
            "seller": row[2],
            "purchase_date": row[3],
            "purchase_price": row[4],
            "warranty_months": row[5]
        }
        for row in results
    ]


# TOOL 2: Investigate warranty using purchase ID
@tool
def check_warranty(purchase_id: int):
    """Check the warranty status of a purchase using its database ID.
    Call this after finding the purchase with search_purchases."""

    return investigate_warranty(purchase_id)


@tool
def list_all_purchases_and_warranties():
    """Investigate all purchases stored in RecallX and return their warranty statuses."""

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("SELECT id FROM purchases ORDER BY id")
    purchase_ids = [row[0] for row in cursor.fetchall()]

    connection.close()

    if not purchase_ids:
        return {"message": "No purchases are currently stored."}

    return [
        investigate_warranty(purchase_id)
        for purchase_id in purchase_ids
    ]

tools = [
    search_purchases,
    check_warranty,
    list_all_purchases_and_warranties
]


# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)

llm_with_tools = llm.bind_tools(tools)


# Agent node
def call_model(state: MessagesState):
    system_message = SystemMessage(
        content="""
        You are RecallX, an agentic warranty investigation assistant.

        Your job is to investigate users' purchase and warranty questions.

        Rules:
        1. Search the purchase database before answering questions
           about a specific product.
        2. Use check_warranty to investigate warranty eligibility.
        3. Never invent purchase details or warranty information.
        4. Base your answers on the database and tool results.
        5. If a purchase is not found, clearly say so.
        6. If warranty information is missing, explain that
           eligibility cannot be determined.
        7. Mention the expiry date and remaining days when available.
        8. Do not claim that a manufacturer or seller has approved
           a claim. You only investigate the recorded warranty data.
        9. For questions about all purchases, use list_all_purchases_and_warranties.
        10. When asked which products are currently under warranty,inspect all purchase results and report only active warranties.
        11. When asked about expired warranties, report products whose status is Expired.
        12. Never assume missing warranty information means the warranty is expired or active.
        """
    )

    response = llm_with_tools.invoke(
        [system_message] + state["messages"]
    )

    return {"messages": [response]}

# Build LangGraph workflow
workflow = StateGraph(MessagesState)

workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools))

workflow.add_edge(START, "agent")

workflow.add_conditional_edges(
    "agent",
    tools_condition,
    {
        "tools": "tools",
        END: END
    }
)

workflow.add_edge("tools", "agent")

agent = workflow.compile()
