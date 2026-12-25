import os
import streamlit as st
from dotenv import load_dotenv
from langchain.agents import create_agent

# THE KEY: .env on your computer, Secrets on the cloud
load_dotenv()
if not os.getenv("ANTHROPIC_API_KEY"):
    os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]

stock = {"flour": 5000, "butter": 800, "cream": 1000}   # grams or ml

# THE MACHINES = THE JOB CARDS
def scale_recipe(amount: float, from_people: int, to_people: int) -> float:
    """Changes an ingredient amount for a different number of people.
    Use it when someone asks how much they need for more or fewer people."""
    return round(amount * to_people / from_people, 2)

def convert_units(amount: float, from_unit: str, to_unit: str) -> float:
    """Converts an amount from one unit to another. Allowed units: g, kg, oz, ml, l, cup.
    Always use this tool for unit conversions."""
    to_grams_or_ml = {"g": 1, "kg": 1000, "oz": 28.35, "ml": 1, "l": 1000, "cup": 240}
    return round(amount * to_grams_or_ml[from_unit] / to_grams_or_ml[to_unit], 2)

def check_stock(ingredient: str) -> str:
    """Checks how much of an ingredient is in stock, in grams or ml.
    Use it when someone asks if we have enough of an ingredient."""
    return str(stock.get(ingredient, "not in stock"))

agent = create_agent(
    model="claude-haiku-5-5",
    tools=[scale_recipe, convert_units, check_stock],
    system_prompt="You are a helpful kitchen assistant. Use the tools for exact numbers.",
)

# SAME INPUTS AND OUTPUTS AS THE OLD ask_kitchen
def ask_kitchen(history):
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    result = agent.invoke({"messages": messages})

    calls = {}
    steps = []
    for m in result["messages"]:
        if m.type == "ai":
            for call in m.tool_calls:
                calls[call["id"]] = call
        elif m.type == "tool":
            call = calls.get(m.tool_call_id, {})
            steps.append(f"{call.get('name')} {call.get('args')} → {m.content}")

    final = result["messages"][-1]
    answer = "".join(b["text"] for b in final.content_blocks if b["type"] == "text")
    return answer, steps

if __name__ == "__main__":
    history = [{"role": "user", "content": "Recipe for 4 uses 200 g butter. How much for 10, in ounces?"}]
    answer, steps = ask_kitchen(history)
    print(steps)
    print(answer)