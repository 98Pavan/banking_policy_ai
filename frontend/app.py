import os
import streamlit as st
import requests
from pathlib import Path

st.set_page_config(
    page_title="Banking Policy AI",
    page_icon="🏦",
    layout="wide"
)
API_URL = os.getenv("API_URL", "http://localhost:8000")


st.markdown("""
<style>
.stApp {
    background: #f4f7fb;
}

[data-testid="stSidebar"] {
    background: #102744;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #ffffff !important;
}

[data-testid="stFileUploaderDropzone"] {
    background: #ffffff !important;
    border: 2px dashed #527dbb !important;
    border-radius: 12px;
}

[data-testid="stFileUploaderDropzone"] * {
    color: #17365d !important;
}

[data-testid="stFileUploaderDropzone"] button,
[data-testid="stSidebar"] .stButton button {
    background: #2463eb !important;
    color: #ffffff !important;
    border: 1px solid #6e9cff !important;
    border-radius: 10px;
    font-weight: 600;
}

[data-testid="stFileUploaderDropzone"] button * {
    color: #ffffff !important;
}

.hero {
    background: linear-gradient(120deg, #102744, #245ba8);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 24px;
}

.hero h1 {
    color: #ffffff !important;
    margin: 0;
}

.hero p {
    color: #dbeafe !important;
    margin-bottom: 0;
}

[data-testid="stChatMessage"] {
    background: #ffffff;
    border: 1px solid #dce5f0;
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
}
/* Uploaded document success messages */
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background-color: #e8f5e9 !important;
    border: 1px solid #81c784 !important;
    border-radius: 10px;
}

[data-testid="stSidebar"] [data-testid="stAlert"] * {
    color: #1b5e20 !important;
}

/* Uploaded document names */
[data-testid="stSidebar"] [data-testid="stFileUploaderFile"] * {
    color: #17365d !important;
}
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "documents" not in st.session_state:
    st.session_state.documents = []


def display_sources(sources):
    seen = set()

    for source in sources:
        if not isinstance(source, dict):
            continue

        name = source.get("source", "Policy Document")
        page = source.get("page", 1)
        key = (name, page)

        if key in seen:
            continue

        seen.add(key)
        title = Path(name).stem.replace("_", " ").title()

        with st.container(border=True):
            st.write(f"📄 {title}")
            st.caption(f"Policy document · Page {page}")


# Sidebar
with st.sidebar:
    st.title("🏦 Banking Policy AI")
    st.caption("Intelligent Banking Assistant")
    st.divider()

    st.subheader("Policy Documents")

    files = st.file_uploader(
        "Select policy PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("Upload Documents", use_container_width=True):
        if not files:
            st.warning("Select a PDF first.")

        for file in files or []:
            if file.name in st.session_state.documents:
                continue

            try:
                with st.spinner(f"Processing {file.name}..."):
                    response = requests.post(
                        f"{API_URL}/upload",
                        files={
                            "file": (
                                file.name,
                                file.getvalue(),
                                "application/pdf"
                            )
                        },
                        timeout=120
                    )
                    response.raise_for_status()

                st.session_state.documents.append(file.name)
                st.success(f"Uploaded: {file.name}")

            except requests.RequestException as e:
                st.error(f"Upload failed: {e}")

    st.divider()
    st.subheader("Uploaded Documents")

    for doc in st.session_state.documents:
        st.write(f"📄 {doc}")

    if not st.session_state.documents:
        st.caption("No documents uploaded this session.")

    st.divider()

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# Main dashboard
st.markdown("""
<div class="hero">
    <h1>Banking Policy Assistant</h1>
    <p>Ask questions and discover answers from your banking policies.</p>
</div>
""", unsafe_allow_html=True)

if not st.session_state.messages:
    st.subheader("How can I help you today?")
    st.caption("Ask a question about your uploaded policies.")

    col1, col2, col3 = st.columns(3)
    col1.info("🏠 Loan Eligibility")
    col2.info("💳 Credit Card Policies")
    col3.info("📋 Account Rules")
    st.divider()


# Chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            st.caption("📚 Policy Sources")
            display_sources(message["sources"])


# Chat input
question = st.chat_input("Ask a banking policy question...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching banking policies..."):
                response = requests.post(
                    f"{API_URL}/ask",
                    json={"question": question},
                    timeout=120
                )
                response.raise_for_status()
                data = response.json()

            answer = data.get("answer", "No answer found.")
            sources = data.get("sources", [])

            st.markdown(answer)

            if sources:
                st.caption("📚 Policy Sources")
                display_sources(sources)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })

        except requests.RequestException as e:
            st.error(f"Backend error: {e}")