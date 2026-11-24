from uuid import UUID, uuid4
from datetime import datetime
from typing import List, Optional, Literal

from pydantic import BaseModel, Field


class SessionCreate(BaseModel):
    user_id: str
    title: Optional[str] = "New Conversation"


class SessionResponse(BaseModel):
    session_id: UUID
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime


class SessionListResponse(BaseModel):
    sessions: List[SessionResponse]


class MessageResponse(BaseModel):
    id: UUID
    session_id: UUID
    role: str
    content: str
    created_at: datetime


class ChatRequest(BaseModel):
    query: str
    user_id: str
    chat_id: UUID = Field(default_factory=uuid4)
    session_id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.now)

class RetrievedNode(BaseModel):
    node_id: str
    text: str
    score: float
    metadata: dict


class ChatResponse(BaseModel):
    query: str
    user_id: UUID
    response: str
    retrieved_context: List[RetrievedNode] = None
    context_count: int
    chat_id: UUID
    session_id: UUID
