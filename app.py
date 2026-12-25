import streamlit as st
from langchain_agent import ask_kitchen

st.title("👨‍🍳 Kitchen Assistant Agent")
st.write("I can scale recipes, convert units and check stock.")

if "messages" not in st.session_state:
    st.session_state.messages = []

def show_steps(steps):
    if steps:
        with st.expander(f"🔧 Tools used ({len(steps)})"):
            for s in steps:
                st.write(s)

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        show_steps(m.get("steps", []))

question = st.chat_input("Ask a kitchen question...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Checking the kitchen..."):
            answer, steps = ask_kitchen(st.session_state.messages)
        st.markdown(answer)
        show_steps(steps)
    st.session_state.messages.append({"role": "assistant", "content": answer, "steps": steps})