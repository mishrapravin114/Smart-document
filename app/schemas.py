from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class MessageBase(BaseModel):
    """Base model for chat messages in the system."""
    content: str = Field(..., description="The actual content/text of the message")
    role: str = Field("user", description="Role of the message sender (user or assistant)")

class MessageCreate(MessageBase):
    """Schema for creating new messages. Inherits all fields from MessageBase."""
    pass

class ThreadBase(BaseModel):
    """Base model for conversation threads."""
    title: Optional[str] = Field(None, description="Optional title/summary of the conversation thread")

class ThreadCreate(ThreadBase):
    """Schema for creating new threads. Inherits all fields from ThreadBase."""
    pass

class ThreadResponse(ThreadBase):
    """Schema for thread responses, including all thread metadata."""
    id: int = Field(..., description="Database ID of the thread")
    openai_thread_id: str = Field(..., description="OpenAI's thread identifier for API communication")
    user_id: int = Field(..., description="ID of the user who owns this thread")
    created_at: datetime = Field(..., description="Timestamp when the thread was created")
    updated_at: datetime = Field(..., description="Timestamp of the last update to this thread")

    class Config:
        from_attributes = True

class FeedbackCreate(BaseModel):
    """Schema for creating user feedback on conversations."""
    is_thumbs_up: bool = Field(..., description="True for thumbs up, False for thumbs down")
    comment: Optional[str] = Field(None, description="Optional feedback comment")
    thread_id: int = Field(..., description="ID of the thread the message belongs to")
