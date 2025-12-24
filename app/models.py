from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Thread(Base):
    """Represents a conversation thread in the database.
    
    A thread is a container for a series of messages between a user and the AI assistant.
    Each thread maintains its own context and history.
    """
    __tablename__ = "threads"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True,
                doc="Unique identifier for the thread in our database")
    openai_thread_id = Column(String, unique=True, nullable=False,
                           doc="OpenAI's thread identifier for API communication")
    user_id = Column(Integer, nullable=False, index=True,
                    doc="ID of the user who owns this thread")
    title = Column(String, nullable=True,
                  doc="Optional title/summary of the thread conversation")
    created_at = Column(DateTime, default=func.now(),
                      doc="Timestamp when the thread was created")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(),
                      doc="Timestamp of the last update to this thread")
