# 👨‍🍳 Kitchen Assistant Agent

**Live app:** https://kitchen-assistant-agent.streamlit.app/

An AI agent for restaurant kitchens. Ask it a question in plain English, and it decides by itself which tools to use: scaling a recipe, converting units, or checking stock.

## What it can do
- **Scale recipes:** "Recipe for 4 uses 200 g butter. How much for 10?"
- **Convert units:** "How many ounces is 500 g of flour?"
- **Check stock:** "Do we have enough cream for 750 ml?"
- **Multi-step questions:** "How much butter for 10 people, in ounces?" (scale first, then convert)
- **General kitchen questions** without tools: "Why do we rest pizza dough?"

The app shows which tools the agent used under each answer.

## How it works (tool use)
1. The question and three tool descriptions are sent to Claude.
2. Claude decides if it needs a tool, and with which inputs.
3. My Python code runs the tool and sends the result back.
4. This repeats in a loop until Claude has everything it needs (max 5 rounds).
5. Claude writes the final answer.

Claude never runs code itself. It only asks, so the maths is always exact.

## Tech stack
Python, Anthropic Claude API (tool use), Streamlit, Streamlit Community Cloud

## Run it locally