"""Database utility functions for common operations."""

import logging
from uuid import UUID
from typing import Optional

from db.connection import SessionLocal
from src.models.database.models import ChatMessage, MessageRole

logger = logging.getLogger(__name__)


def persist_chat_message(
    session_id: UUID,
    role: MessageRole,
    content: str,
    metadata_json: Optional[dict] = None,
) -> Optional[ChatMessage]:
    """Persist a chat message to the database.
    
    Args:
        session_id: The chat session UUID
        role: The message role (user, assistant, or system)
        content: The message content
        metadata_json: Optional metadata dictionary to store
        
    Returns:
        The created ChatMessage instance, or None if persistence failed
    """
    db = SessionLocal()
    try:
        message = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            metadata_json=metadata_json or {}
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        logger.info(f"Persisted {role.value} message for session {session_id}")
        return message
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to persist chat message: {str(e)}")
        return None
    finally:
        db.close()
