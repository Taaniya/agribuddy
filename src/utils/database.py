"""Database utility functions for common operations."""

import logging
from uuid import UUID
from typing import Optional

from db.connection import SessionLocal
from src.models.database.db_models import ChatMessage, ChatSession, User, MessageRole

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


def create_chat_session(
    user_id: str,
    title: str = "New Conversation",
) -> Optional[ChatSession]:
    """Create a new chat session.
    
    Args:
        user_id: The user ID (as string, will be converted to UUID)
        title: Optional title for the session
        
    Returns:
        The created ChatSession instance, or None if creation failed
    """
    db = SessionLocal()
    try:
        # First ensure user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            # Create user if doesn't exist with unique email
            user = User(id=user_id, email=f"user_{user_id}@temp.local")
            db.add(user)
            db.commit()
            db.refresh(user)
        
        session = ChatSession(
            user_id=user_id,
            title=title
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        logger.info(f"Created chat session {session.id} for user {user_id}")
        return session
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to create chat session: {str(e)}")
        return None
    finally:
        db.close()


def list_user_sessions(user_id: str) -> list[ChatSession]:
    """List all chat sessions for a user.
    
    Args:
        user_id: The user ID
        
    Returns:
        List of ChatSession instances
    """
    db = SessionLocal()
    try:
        sessions = db.query(ChatSession).filter(
            ChatSession.user_id == user_id
        ).order_by(ChatSession.updated_at.desc()).all()
        return sessions
    except Exception as e:
        logger.error(f"Failed to list sessions: {str(e)}")
        return []
    finally:
        db.close()


def get_session_messages(session_id: UUID) -> list[ChatMessage]:
    """Get all messages for a session.
    
    Args:
        session_id: The session UUID
        
    Returns:
        List of ChatMessage instances ordered by created_at
    """
    db = SessionLocal()
    try:
        messages = db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id
        ).order_by(ChatMessage.created_at.asc()).all()
        return messages
    except Exception as e:
        logger.error(f"Failed to get session messages: {str(e)}")
        return []
    finally:
        db.close()


def delete_chat_session(session_id: UUID) -> bool:
    """Delete a chat session and all its messages.
    
    Args:
        session_id: The session UUID
        
    Returns:
        True if deletion succeeded, False otherwise
    """
    db = SessionLocal()
    try:
        session = db.query(ChatSession).filter(
            ChatSession.id == session_id
        ).first()
        if session:
            db.delete(session)
            db.commit()
            logger.info(f"Deleted chat session {session_id}")
            return True
        return False
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete session: {str(e)}")
        return False
    finally:
        db.close()
