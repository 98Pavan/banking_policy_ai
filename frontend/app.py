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

# ---------------- CSS ----------------

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

/* Dark sidebar */
[data-testid="stSidebar"],
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"] {
    background-color: #102744 !important;
}

/* Sidebar text */
[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

/* Upload area */
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
    background-color: #1e3a5f !important;
    border: 2px dashed #60a5fa !important;
    border-radius: 12px;
}

/* Sidebar buttons */
[data-testid="stSidebar"] button {
    background-color: #2563eb !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px;
}

/* Uploaded files */
[data-testid="stSidebar"] [data-testid="stFileUploaderFile"] {
    background-color: #1e3a5f !important;
    border-radius: 8px;
}

/* Processing and status messages */
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background-color: #164e63 !important;
    border: 1px solid #22d3ee !important;
}

/* Sidebar divider */
[data-testid="stSidebar"] hr {
    border-color: #426184 !important;
}

/* Main dashboard */
.hero {
    background: linear-gradient(120deg, #102744, #2563eb);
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
}

[data-testid="stChatMessage"] {
    background-color: #ffffff;
    border: 1px solid #dce5f0;
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "documents" not in st.session_state:
    st.session_state.documents = []


# ---------------- SOURCES ----------------

def display_sources(sources):
    seen = set()

    with st.expander("📚 Policy Sources"):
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

            st.markdown(f"**📄 {title}**")
            st.caption(f"Policy document · Page {page}")


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.title("🏦 Banking Policy AI")
    st.caption("Intelligent Banking Assistant")
    st.divider()

    st.subheader("📂 Policy Documents")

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
    st.subheader("📄 Uploaded Documents")

    for doc in st.session_state.documents:
        st.write(f"📄 {doc}")

    if not st.session_state.documents:
        st.caption("No documents uploaded this session.")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ---------------- MAIN DASHBOARD ----------------

st.markdown("""
<div class="hero">
    <h1>🏦 Banking Policy Assistant</h1>
    <p>Ask questions and discover answers from your banking policies.</p>
</div>
""", unsafe_allow_html=True)

if not st.session_state.messages:
    st.subheader("How can I help you today?")
    st.caption("Upload a policy PDF and ask a question.")

    col1, col2, col3 = st.columns(3)

    col1.info("🏠 Loan Eligibility")
    col2.info("💳 Credit Card Policies")
    col3.info("📋 Account Rules")

    st.divider()


# ---------------- CHAT HISTORY ----------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            display_sources(message["sources"])


# ---------------- CHAT INPUT ----------------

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
                display_sources(sources)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })

        except requests.RequestException as e:
            st.error(f"Backend error: {e}")
