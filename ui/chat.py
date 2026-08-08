"""
Main chat interface component.

Handles:
- Chat input/output with streaming display
- Message rendering with role-based styling
- Integration with the Financial Research Coordinator
"""

import streamlit as st

from agents.coordinator import FinancialCoordinator
from memory.conversation_memory import ConversationMemoryManager
from memory.investor_profile import InvestorProfileStore
from config.settings import get_settings


def render_chat():
    """Render the main chat interface."""
    _render_header()
    _render_messages()
    _handle_input()


def _render_header():
    """Render the AlphaVest Capital header."""
    st.markdown(
        """
        <div class="main-header">
            <h1>🏛️ AlphaVest Capital</h1>
            <p>AI-Powered Investment Research Assistant</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_messages():
    """Display all messages in the conversation."""
    for message in st.session_state.get("messages", []):
        role = message["role"]
        content = message["content"]

        with st.chat_message(role):
            st.markdown(content)

            # Show expandable sections for assistant messages with extra data
            if role == "assistant" and "extra" in message:
                extra = message["extra"]
                _render_expandable_sections(extra)


def _render_expandable_sections(extra: dict):
    """Render expandable sections for research results."""

    # Latest News
    if extra.get("news"):
        with st.expander("📰 Latest News", expanded=False):
            st.markdown(extra["news"])

    # Retrieved PDF Chunks
    if extra.get("pdf_chunks"):
        with st.expander("📄 Retrieved PDF Chunks", expanded=False):
            st.markdown(extra["pdf_chunks"])

    # Financial Calculations
    if extra.get("calculations"):
        with st.expander("📊 Financial Calculations", expanded=False):
            st.markdown(extra["calculations"])

    # Sources
    if extra.get("sources"):
        with st.expander("🔗 Sources", expanded=False):
            for source in extra["sources"]:
                st.markdown(f"- {source}")


def _handle_input():
    """Handle user chat input."""
    user_input = st.chat_input(
        "Ask about companies, markets, or your uploaded reports..."
    )

    if not user_input:
        return

    # Add user message to state
    st.session_state["messages"].append({"role": "user", "content": user_input})

    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)

    # Process with coordinator
    with st.chat_message("assistant"):
        with st.spinner("🔍 Researching..."):
            result = _process_query(user_input)

        # Display main response
        st.markdown(result["response"])

        # Show expandable sections
        extra = {
            "news": result.get("news", ""),
            "pdf_chunks": result.get("pdf_chunks", ""),
            "calculations": result.get("research", ""),
            "sources": result.get("sources", []),
        }
        _render_expandable_sections(extra)

    # Add assistant message to state
    st.session_state["messages"].append({
        "role": "assistant",
        "content": result["response"],
        "extra": extra,
    })

    # Store report/comparison if generated
    if result.get("report"):
        st.session_state["current_report"] = result["report"]
    if result.get("comparison"):
        st.session_state["comparison_data"] = result["comparison"]

    # Save to conversation memory
    _save_to_memory(user_input, result["response"])


def _process_query(user_input: str) -> dict:
    """Process user input through the coordinator."""
    settings = get_settings()
    investor_name = st.session_state.get("investor_name", "default")

    coordinator = FinancialCoordinator(
        investor_name=investor_name,
        settings=settings,
    )

    try:
        return coordinator.process_query(user_input)
    except Exception as e:
        return {
            "intent": "error",
            "response": f"I encountered an error processing your request: {str(e)}",
            "news": "",
            "research": "",
            "pdf_chunks": "",
            "report": None,
            "comparison": None,
            "sources": [],
        }


def _save_to_memory(user_input: str, response: str):
    """Save the exchange to persistent conversation memory."""
    try:
        session_id = st.session_state.get("session_id", "")
        if session_id:
            memory_manager = ConversationMemoryManager(session_id=session_id)
            memory_manager.chat_history.add_user_message(user_input)
            memory_manager.chat_history.add_ai_message(response)
    except Exception:
        pass  # Non-critical
