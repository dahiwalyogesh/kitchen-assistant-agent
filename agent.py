import os
from anthropic import Anthropic
from dotenv import load_dotenv
import streamlit as st

load_dotenv()
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
  api_key = st.secrets["ANTHROPIC_API_KEY"] # try streamlit secrets(cloud)
client = Anthropic(api_key = api_key)
# the machines
stock = {"flour": 5000, "butter":800, "cream":1000} #gram or ml
def scale_recipe(amount, from_people, to_people):
  return round(amount*to_people/from_people, 2)
def convert_units(amount, from_unit, to_unit):
  to_grams_or_ml = {"g":1, "kg":1000, "oz":28.35, "ml":1, "l":1000, "cup":240}
  return round(amount*to_grams_or_ml[from_unit]/to_grams_or_ml[to_unit], 2)
def check_stock(ingredient):
  return stock.get(ingredient, "not in stock")
units = ["g", "kg", "oz", "ml", "l", "cup"]
tools = [
    {
        "name": "scale_recipe",
        "description": "Changes an ingredient amount for a different number of people. "
                       "Use it when someone asks how much they need for more or fewer people.",
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Amount in the original recipe"},
                "from_people": {"type": "integer", "description": "People the recipe is for now"},
                "to_people": {"type": "integer", "description": "People they want to cook for"},
            },
            "required": ["amount", "from_people", "to_people"],
        },
    },
    {
        "name": "convert_units",
        "description": "Converts an amount from one unit to another, like grams to ounces "
                       "or ml to cups. Always use this tool for unit conversions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "The number to convert"},
                "from_unit": {"type": "string", "enum": units, "description": "The unit the amount is in now"},
                "to_unit": {"type": "string", "enum": units, "description": "The unit the user wants the answer in"},
            },
            "required": ["amount", "from_unit", "to_unit"],
        },
    },
    {
        "name": "check_stock",
        "description": "Checks how much of an ingredient is in stock, in grams or ml. "
                       "Use it when someone asks if we have enough of an ingredient.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ingredient": {"type": "string", "description": "The ingredient name, for example butter"},
            },
            "required": ["ingredient"],
        },
    },
]
# the kitchen pass
def run_tool(name, inputs):
  if name == "scale_recipe":
    return scale_recipe(**inputs)
  elif name == "convert_units":
    return convert_units(**inputs)
  elif name == "check_stock":
    return check_stock(**inputs)
  return "Error: unknow tool"
# the agent
def ask_kitchen(history, max_round= 5):
  messages = [{"role":m["role"], "content":m["content"]} for m in history]
  steps = []
  for round_number in range(1, max_round + 1):
    response = client.messages.create(
      model = "claude-haiku-5-5", max_tokens = 1000, tools = tools, messages = messages
    )
    if response.stop_reason !="tool_use":
      answer = "".join(b.text for b in response.content if b.type == "text")
      return answer, steps
    messages.append({"role":"assistant", "content":response.content})
    results = []
    for block in response.content:
      if  block.type == "tool_use":
        result = run_tool(block.name, block.input)
        steps.append(f"{block.name} {block.input} -> {result}")
        results.append({"type":"tool_result", "tool_use_id":block.id, "content":str(result)})
    messages.append({"role":"user", "content":results})
  return "Sorry, that took to many step.", steps
if __name__ == "__main__":
  history = [{"role":"user", "content":"Recipe for 4 uses 200 g butter. how much for 10?"}]
  answer, steps = ask_kitchen(history)
  print(steps)
  print(answer)