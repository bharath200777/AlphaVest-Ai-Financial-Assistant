"""
Streamlit sidebar components.

Handles:
- PDF file upload (annual / quarterly reports)
- Build Knowledge Base button
- View uploaded reports
- Previous conversations list
- Clear Chat button
"""

import os
import shutil
from pathlib import Path

import streamlit as st

from config.settings import get_settings
from rag.document_processor import DocumentProcessor
from memory.conversation_memory import ConversationMemoryManager


def render_sidebar():
    """Render the complete sidebar UI."""
    settings = get_settings()
    settings.ensure_directories()

    with st.sidebar:
        st.markdown("## 🏛️ AlphaVest Capital")
        st.markdown("*AI Investment Research Assistant*")
        st.divider()

        _render_upload_section(settings)
        st.divider()
        _render_knowledge_base_section(settings)
        st.divider()
        _render_uploaded_reports(settings)
        st.divider()
        _render_conversation_history(settings)
        st.divider()
        _render_investor_profile()
        st.divider()
        _render_clear_chat()


def _render_upload_section(settings):
    """File upload for annual/quarterly reports."""
    st.markdown("### 📁 Upload Reports")

    doc_type = st.selectbox(
        "Document Type",
        ["annual_report", "quarterly_report", "investor_presentation", "financial_statement"],
        format_func=lambda x: x.replace("_", " ").title(),
    )

    company_name = st.text_input("Company Name (optional)", placeholder="e.g. Apple Inc.")

    uploaded_files = st.file_uploader(
        "Upload PDF Documents",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload annual reports, quarterly reports, or financial statements.",
    )

    if uploaded_files:
        if st.button("📤 Upload & Process", type="primary", use_container_width=True):
            with st.spinner("Processing documents..."):
                processor = DocumentProcessor(settings)
                results = []

                for uploaded_file in uploaded_files:
                    # Save to uploads directory
                    save_path = Path(settings.upload_dir) / uploaded_file.name
                    with open(save_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    # Ingest into ChromaDB
                    result = processor.ingest_pdf(
                        str(save_path),
                        doc_type=doc_type,
                        company_name=company_name or None,
                    )
                    results.append(result)

                # Show results
                for result in results:
                    if result["status"] == "success":
                        st.success(
                            f"✅ {result['filename']}: "
                            f"{result['num_chunks']} chunks indexed"
                        )
                    else:
                        st.error(f"❌ {result.get('message', 'Processing failed')}")

                st.session_state["knowledge_base_built"] = True

                # Update uploaded docs list
                if "uploaded_docs" not in st.session_state:
                    st.session_state["uploaded_docs"] = []
                for uf in uploaded_files:
                    if uf.name not in st.session_state["uploaded_docs"]:
                        st.session_state["uploaded_docs"].append(uf.name)


def _render_knowledge_base_section(settings):
    """Build / rebuild knowledge base button."""
    st.markdown("### 🔨 Knowledge Base")

    processor = DocumentProcessor(settings)
    doc_count = processor.get_document_count()

    st.metric("Indexed Chunks", doc_count)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔄 Rebuild", use_container_width=True):
            with st.spinner("Rebuilding knowledge base..."):
                # Re-ingest all PDFs in upload directory
                upload_dir = Path(settings.upload_dir)
                pdf_files = list(upload_dir.glob("*.pdf"))

                if not pdf_files:
                    st.warning("No PDF files found in uploads.")
                else:
                    processor.clear()
                    for pdf_file in pdf_files:
                        processor.ingest_pdf(str(pdf_file))
                    st.success(f"Rebuilt with {len(pdf_files)} documents.")
                    st.session_state["knowledge_base_built"] = True

    with col2:
        if st.button("🗑️ Clear KB", use_container_width=True):
            processor.clear()
            st.success("Knowledge base cleared.")
            st.session_state["knowledge_base_built"] = False


def _render_uploaded_reports(settings):
    """Show list of uploaded reports."""
    st.markdown("### 📋 Uploaded Reports")

    upload_dir = Path(settings.upload_dir)

    if upload_dir.exists():
        pdf_files = sorted(upload_dir.glob("*.pdf"))
        if pdf_files:
            for pdf_file in pdf_files:
                size_kb = pdf_file.stat().st_size / 1024
                st.markdown(f"📄 **{pdf_file.name}** ({size_kb:.0f} KB)")
        else:
            st.caption("No reports uploaded yet.")
    else:
        st.caption("No reports uploaded yet.")


def _render_conversation_history(settings):
    """Show previous conversations and allow switching."""
    st.markdown("### 💬 Conversations")

    sessions = ConversationMemoryManager.list_sessions(settings)

    if sessions:
        # Current session
        current = st.session_state.get("session_id", "")
        st.caption(f"Current: `{current[:8]}...`" if current else "No active session")

        # Previous sessions
        for session_id in sessions[-10:]:  # Show last 10
            label = f"{session_id[:12]}..."
            col1, col2 = st.columns([3, 1])
            with col1:
                if st.button(f"💬 {label}", key=f"load_{session_id}"):
                    st.session_state["session_id"] = session_id
                    st.session_state["messages"] = []
                    st.rerun()
            with col2:
                if st.button("🗑️", key=f"del_{session_id}"):
                    ConversationMemoryManager.delete_session(session_id, settings)
                    st.rerun()
    else:
        st.caption("No previous conversations.")


def _render_investor_profile():
    """Show/edit investor profile settings."""
    st.markdown("### 👤 Investor Profile")

    investor_name = st.text_input(
        "Your Name",
        value=st.session_state.get("investor_name", ""),
        placeholder="Enter your name",
    )

    if investor_name:
        st.session_state["investor_name"] = investor_name

    risk_profile = st.selectbox(
        "Risk Profile",
        ["conservative", "moderate", "aggressive"],
        index=1,
    )
    st.session_state["risk_profile"] = risk_profile


def _render_clear_chat():
    """Clear current chat."""
    if st.button("🗑️ Clear Chat", use_container_width=True, type="secondary"):
        st.session_state["messages"] = []
        st.session_state["current_report"] = None
        st.session_state["comparison_data"] = None
        st.rerun()
