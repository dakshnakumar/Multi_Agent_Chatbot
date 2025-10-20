# app.py
import streamlit as st
import requests
import uuid

# --- Page Configuration ---
st.set_page_config(
    page_title="Chat with Alex",
    page_icon="🤖",
    layout="centered"
)

# --- Backend URL ---
BACKEND_URL = "http://127.0.0.1:8000/chat"

# --- App Title ---
st.title("Chat with Alex, your GenAI Analyst 💬")
st.caption("I'm Alex, a research analyst specializing in Generative AI. Ask me about AI libraries, tools, and trends!")

# --- Session State for Chat History ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Generate a unique session ID if it doesn't exist
if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# --- Display Prior Chat Messages ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Chat Input from User ---
if prompt := st.chat_input("What would you like to know?"):
    # Add user message to session state and display it
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # --- Get Bot Response ---
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        try:
            # Call the backend API
            api_response = requests.post(
                BACKEND_URL,
                json={"message": prompt, "session_id": st.session_state.session_id}
            )
            api_response.raise_for_status() # Raise an exception for bad status codes

            full_response = api_response.json().get("response", "Sorry, something went wrong.")
            message_placeholder.markdown(full_response)

        except requests.exceptions.RequestException as e:
            st.error(f"Could not connect to the backend: {e}")
            full_response = "Error: Could not get a response from the server."

        # Add bot response to session state
        st.session_state.messages.append({"role": "assistant", "content": full_response})