
import requests
import streamlit as st

# FastAPI backend URL
API_URL = "http://127.0.0.1:8000/chat"

# Page configuration
st.set_page_config(
    page_title="DataOps AI",
    page_icon="🤖",
    layout="centered"
)

# Application title
st.title("🤖 DataOps AI")
st.caption("Intelligent Data Pipeline Troubleshooting Assistant")

# Store conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# User input
question = st.chat_input("Ask about a pipeline failure...")

if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    # Send question to FastAPI
    with st.chat_message("assistant"):
        with st.spinner("Investigating your pipeline issue..."):

            try:
                response = requests.post(
                    API_URL,
                    json={"question": question},
                    timeout=180
                )

                response.raise_for_status()

                answer = response.json()["answer"]

                st.write(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except requests.RequestException as exc:
                st.error(f"Backend connection failed: {exc}")
