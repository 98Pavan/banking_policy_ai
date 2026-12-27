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

# ================= UI DESIGN =================

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #f1f5f9;
}

/* Complete sidebar background */
[data-testid="stSidebar"],
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"] {
    background-color: #0f172a !important;
}

/* Sidebar text */
[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

/* Upload section */
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background-color: #172b46 !important;
    padding: 15px;
    border-radius: 14px;
}

/* Upload dropzone */
[data-testid="stFileUploaderDropzone"] {
    background-color: #203a5c !important;
    border: 2px dashed #60a5fa !important;
    border-radius: 12px !important;
}

/* Upload text */
[data-testid="stFileUploaderDropzone"] * {
    color: #e2e8f0 !important;
}

/* Uploaded document row */
[data-testid="stFileUploaderFile"],
[data-testid="stFileUploaderFile"] > div {
    background-color: #203a5c !important;
    color: #ffffff !important;
    border-radius: 8px;
}

/* Sidebar buttons */
[data-testid="stSidebar"] button {
    background-color: #2563eb !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
}

/* Sidebar alerts */
[data-testid="stSidebar"] [data-testid="stAlert"],
[data-testid="stSidebar"] [data-testid="stAlert"] > div {
    background-color: #164e63 !important;
    color: #cffafe !important;
}

/* Custom processing card */
.status-card {
    background: #1e3a5f;
    color: #e2e8f0;
    border-left: 4px solid #38bdf8;
    padding: 15px;
    border-radius: 10px;
    margin: 10px 0;
    font-size: 14px;
}

/* Success card */
.success-card {
    background: #064e3b;
    color: #a7f3d0;
    border-left: 4px solid #34d399;
    padding: 15px;
    border-radius: 10px;
    margin: 10px 0;
}

/* Error card */
.error-card {
    background: #7f1d1d;
    color: #fecaca;
    padding: 15px;
    border-radius: 10px;
}

/* Document card */
.document-card {
    background: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 8px;
    overflow-wrap: anywhere;
}

/* Main header */
.hero {
    background: linear-gradient(120deg, #0f172a, #1d4ed8);
    padding: 35px;
    border-radius: 20px;
    margin-bottom: 25px;
}

.hero h1 {
    color: white !important;
    font-size: 34px;
    margin: 0;
}

.hero p {
    color: #dbeafe !important;
    margin-bottom: 0;
    font-size: 16px;
}

/* Feature cards */
.feature-card {
    background: white;
    border: 1px solid #dbe3ef;
    border-radius: 15px;
    padding: 22px;
    color: #17365d;
    text-align: center;
    box-shadow: 0 3px 10px rgba(0,0,0,0.05);
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #dbe3ef;
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
}

</style>
""", unsafe_allow_html=True)

# ================= SESSION =================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "documents" not in st.session_state:
    st.session_state.documents = []


# ================= SOURCES =================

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

            st.write(f"📄 {title}")
            st.caption(f"Page {page}")


# ================= SIDEBAR =================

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

    if st.button("⬆️ Upload Documents", use_container_width=True):

        if not files:
            st.warning("Select a PDF first.")

        for file in files or []:

            if file.name in st.session_state.documents:
                continue

            status = st.empty()

            try:
                status.markdown(
                    '<div class="status-card">'
                    '⏳ Processing document...'
                    '</div>',
                    unsafe_allow_html=True
                )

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

                status.markdown(
                    '<div class="success-card">'
                    '✓ Document uploaded successfully'
                    '</div>',
                    unsafe_allow_html=True
                )

            except requests.RequestException:
                status.markdown(
                    '<div class="error-card">'
                    'Upload failed. Please try again.'
                    '</div>',
                    unsafe_allow_html=True
                )

    st.divider()

    st.subheader("📄 Uploaded Documents")

    if not st.session_state.documents:
        st.caption("No documents uploaded this session.")

    for doc in st.session_state.documents:
        st.markdown(
            f'<div class="document-card">📄 {doc}</div>',
            unsafe_allow_html=True
        )

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ================= MAIN DASHBOARD =================

st.markdown("""
<div class="hero">
    <h1>🏦 Banking Policy Assistant</h1>
    <p>AI-powered banking policy search and document analysis.</p>
</div>
""", unsafe_allow_html=True)


if not st.session_state.messages:

    st.subheader("How can I help you today?")
    st.caption("Upload your policy documents and ask a question.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <h2>🏠</h2>
            <b>Loan Eligibility</b>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
            <h2>💳</h2>
            <b>Credit Card Policies</b>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature-card">
            <h2>📋</h2>
            <b>Account Rules</b>
        </div>
        """, unsafe_allow_html=True)

    st.divider()


# ================= CHAT HISTORY =================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):
            display_sources(message["sources"])


# ================= CHAT INPUT =================

question = st.chat_input("Ask a banking policy question...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        status = st.empty()

        status.info("🔍 Searching banking policies...")

        try:
            response = requests.post(
                f"{API_URL}/ask",
                json={"question": question},
                timeout=120
            )

            response.raise_for_status()
            data = response.json()

            status.empty()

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

        except requests.RequestException:
            status.error("Backend connection failed. Please try again.")
