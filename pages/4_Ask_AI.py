"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os # Imported to acess environment variables

import streamlit as st # Imported to create the web interface
 # Importing functions from app_model for Ai interactions, database access and user authentication
from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import session

# Sets the page configuration and layout
st.set_page_config(page_title="AI Assistant", layout="wide")
session.require_login()

# Looks for the API key required to communicate with the AI service
def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:          # no secrets file, or no such key
        return None

username = st.session_state["username"]
st.title(f"WELCOME! {username}")
st.caption("Ask your AI questions about your data")
st.caption(f"Provider: {AI_PROVIDER}")

# Checks if the API key exists or not
api_key = find_api_key()
if not api_key:
    # Displays instructions if API key is missing
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

# Connects and retrieves the COVID-19 dataset from the SQLite database
conn = connect_database()
df = get_all_records(conn)
conn.close() # close connection after retrieving
if df.empty: # Checks if database contains any records
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

if "chat" not in st.session_state:
    st.session_state["chat"] = []

# Display all previous messages stored in the chat history
for message in st.session_state["chat"]:
    with st.chat_message(message["role"]): # creates chat message container for user or the ai assistant
        st.write(message["content"])

# Allows the user to ask questions about the dataset
question = st.chat_input("Ask a question about the data")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state["chat"])
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

   # Store the question response in the chat history
if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()