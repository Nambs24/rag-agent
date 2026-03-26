import sys
import os

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

import streamlit as st
from agent_runner import AgentSession
from dotenv import load_dotenv

# =========================
# INITIAL SETUP
# =========================
load_dotenv()

st.set_page_config(
    page_title="RAG Agent",
    page_icon="📄",
    layout="wide"
)

st.title("📄 RAG Document Assistant")
st.caption("Upload a document, get a summary, and ask questions")

# =========================
# SESSION STATE INIT
# =========================
if "agent" not in st.session_state:
    st.session_state.agent = AgentSession()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "stage" not in st.session_state:
    st.session_state.stage = "upload"  # upload → chat

agent = st.session_state.agent

# =========================
# STAGE 1: FILE UPLOAD
# =========================
if st.session_state.stage == "upload":

    st.subheader("Upload a document")

    file = st.file_uploader("Upload file", type=["pdf", "docx", "txt"])

    if st.button("Submit Document"):

        if file is None:
            st.warning("Please upload a file first.")
        else:
            # Run agent (triggers ingest + summary)
            response = agent.ask("", file)

            # Store as assistant message
            st.session_state.chat_history.append(
                {"role": "assistant", "content": response}
            )

            # Move to chat stage
            st.session_state.stage = "chat"
            st.rerun()

# =========================
# STAGE 2: CHAT UI
# =========================
elif st.session_state.stage == "chat":

    # 🔹 Upload new document (still available)
    with st.sidebar:
        st.subheader("📂 Upload New Document")

        new_file = st.file_uploader(
            "Upload file",
            type=["pdf", "docx", "txt"],
            key="new_upload"
        )

        if st.button("Submit New Document"):
            if new_file is None:
                st.warning("Please upload a file first.")
            else:
                response = agent.ask("", new_file)

                st.session_state.chat_history.append(
                    {"role": "assistant", "content": response}
                )

                st.rerun()

    # =========================
    # DISPLAY CHAT HISTORY
    # =========================
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # =========================
    # USER INPUT (AUTO-CLEARS)
    # =========================
    user_input = st.chat_input("Ask something about the document...")

    if user_input:
        # Add user message
        st.session_state.chat_history.append(
            {"role": "user", "content": user_input}
        )

        with st.chat_message("user"):
            st.markdown(user_input)

        # =========================
        # RUN AGENT
        # =========================
        response = agent.ask(user_input)

        # =========================
        # DISPLAY RESPONSE
        # =========================
        with st.chat_message("assistant"):
            st.markdown(response)

        # Save response
        st.session_state.chat_history.append(
            {"role": "assistant", "content": response}
        )