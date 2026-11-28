"""
Conversation & trip context memory wrapper backed by SQLite DatabaseManager.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from database.db import DatabaseManager


class AgentMemory:
    """Manages short-term active trip context and persistent SQLite chat history."""

    def __init__(self, db: Optional[DatabaseManager] = None, session_id: str = "default"):
        self.db = db or DatabaseManager()
        self.session_id = session_id

    def append_message(
        self,
        role: str,
        content: str,
        trip_id: Optional[int] = None,
        tool_calls: Optional[List[Dict[str, Any]]] = None,
    ) -> int:
        return self.db.add_chat_message(
            session_id=self.session_id,
            role=role,
            content=content,
            trip_id=trip_id,
            tool_calls=tool_calls,
        )

    def get_history(self, limit: int = 30) -> List[Dict[str, Any]]:
        return self.db.get_chat_history(session_id=self.session_id, limit=limit)

    def clear_history(self) -> int:
        return self.db.clear_chat_history(session_id=self.session_id)
