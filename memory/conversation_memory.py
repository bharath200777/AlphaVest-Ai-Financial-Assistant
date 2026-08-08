"""
Conversation memory: short-term (windowed) and persistent (SQLite-backed).

Short-term memory keeps the last k messages in the current session.
Persistent memory saves full conversation history to SQLite so it
survives across page reloads and sessions.

NOTE: Uses langchain_community's SQLChatMessageHistory directly
instead of the deprecated ConversationBufferWindowMemory.
"""

import sqlite3
from pathlib import Path
from typing import Optional

from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_community.chat_message_histories import SQLChatMessageHistory

from config.settings import get_settings


class ConversationMemoryManager:
    """
    Manages both short-term (in-session) and persistent (SQLite) conversation memory.

    Instead of the deprecated ConversationBufferWindowMemory, this class
    directly manages a SQLChatMessageHistory and provides windowed access
    to the last k messages.
    """

    def __init__(self, session_id: str, settings=None, window_k: int = 10):
        """
        Args:
            session_id: Unique identifier for this conversation session.
            settings: Application settings (loaded from .env if None).
            window_k: Number of recent message pairs to keep in short-term window.
        """
        self.settings = settings or get_settings()
        self.settings.ensure_directories()
        self.session_id = session_id
        self.window_k = window_k

        # Persistent: SQLite-backed message history
        self._chat_history = SQLChatMessageHistory(
            session_id=self.session_id,
            connection=f"sqlite:///{self.settings.conversations_db_path}",
        )

    @property
    def chat_history(self) -> BaseChatMessageHistory:
        """The underlying SQLite-backed chat history."""
        return self._chat_history

    def add_user_message(self, message: str) -> None:
        """Add a user message to the persistent history."""
        self._chat_history.add_user_message(message)

    def add_ai_message(self, message: str) -> None:
        """Add an AI message to the persistent history."""
        self._chat_history.add_ai_message(message)

    def get_messages(self) -> list[BaseMessage]:
        """Return all persisted messages for this session."""
        return self._chat_history.messages

    def get_recent_messages(self, k: Optional[int] = None) -> list[BaseMessage]:
        """Return the last k message pairs (defaults to window_k)."""
        messages = self._chat_history.messages
        limit = k or self.window_k
        # Each exchange is 2 messages (human + ai), so take last limit*2
        return messages[-(limit * 2):]

    def get_chat_history_for_prompt(self, k: Optional[int] = None) -> list[BaseMessage]:
        """
        Get recent messages formatted for injection into a prompt.
        This replaces what ConversationBufferWindowMemory used to do.
        """
        return self.get_recent_messages(k)

    def clear(self) -> None:
        """Clear all messages for this session."""
        self._chat_history.clear()

    @staticmethod
    def list_sessions(settings=None) -> list[str]:
        """Return a list of all session IDs that have stored conversations."""
        s = settings or get_settings()
        db_path = s.conversations_db_path

        if not Path(db_path).exists():
            return []

        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.execute(
                "SELECT DISTINCT session_id FROM message_store ORDER BY session_id"
            )
            sessions = [row[0] for row in cursor.fetchall()]
            conn.close()
            return sessions
        except Exception:
            return []

    @staticmethod
    def delete_session(session_id: str, settings=None) -> bool:
        """Delete all messages for a specific session."""
        s = settings or get_settings()
        try:
            conn = sqlite3.connect(s.conversations_db_path)
            conn.execute(
                "DELETE FROM message_store WHERE session_id = ?", (session_id,)
            )
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
