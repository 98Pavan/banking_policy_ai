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
    color: white !important;
}

.hero {
    background: linear-gradient(120deg, #102744, #2563eb);
    padding: 32px;
    border-radius: 18px;
    margin-bottom: 25px;
    color: white;
}

.hero h1 {
    color: white;
    margin: 0;
    font-size: 36px;
}

.hero p {
    color: #dbeafe;
    margin-top: 10px;
}

[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #dce5f0;
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
}

[data-testid="stFileUploaderDropzone"] {
    background: white;
    border: 2px dashed #527dbb;
    border-radius: 12px;
}

.stButton button {
    border-radius: 10px;
}

[data-testid="stSidebar"] .stButton button {
    background: #2563eb;
    color: white;
    border: none;
}

[data-testid="stSidebar"] .stButton button p {
    color: white !important;
}
[data-testid="stSidebar"],
[data-testid="stSidebarContent"] {
    background-color: #102744 !important;
}

/* Dark sidebar */
[data-testid="stSidebar"],
[data-testid="stSidebarContent"] {
    background-color: #102744 !important;
}

/* Upload area */
[data-testid="stFileUploaderDropzone"] {
    background-color: #1e3a5f !important;
    border: 2px dashed #60a5fa !important;
    border-radius: 12px;
}

/* Upload text */
[data-testid="stFileUploaderDropzone"] * {
    color: #e2e8f0 !important;
}

/* Upload buttons */
[data-testid="stSidebar"] button {
    background-color: #2563eb !important;
    color: white !important;
    border: none !important;
    border-radius: 10px;
}

/* Processing and success messages */
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background-color: #164e63 !important;
    border: 1px solid #22d3ee !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] * {
    color: #cffafe !important;
}

/* Sidebar headings and labels */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #e2e8f0 !important;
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

    if not st.session_state.documents:
        st.caption("No documents uploaded this session.")

    for doc in st.session_state.documents:
        st.write(f"📄 {doc}")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ---------------- MAIN DASHBOARD ----------------

st.markdown("""
<div class="hero">
    <h1>🏦 Banking Policy Assistant</h1>
    <p>AI-powered policy search, document analysis,
    and banking compliance assistance.</p>
</div>
""", unsafe_allow_html=True)

# ---------------- WELCOME ----------------

if not st.session_state.messages:
    st.subheader("How can I help you today?")
    st.caption("Upload a policy PDF and ask a question.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("🏠 **Loan Eligibility**")

    with col2:
        st.info("💳 **Credit Card Policies**")

    with col3:
        st.info("📋 **Account Rules**")

    st.divider()

    st.markdown("**Example questions**")
    st.caption("What are the loan eligibility requirements?")
    st.caption("What documents are required for account opening?")
    st.caption("What are the credit card policy rules?")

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
