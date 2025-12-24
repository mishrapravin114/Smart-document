from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict
from openai import OpenAI
from sse_starlette.sse import EventSourceResponse
import json
import asyncio
from datetime import datetime

from models import Thread
from schemas import ThreadCreate, ThreadResponse, MessageCreate, FeedbackCreate
from main import get_db
from utils.jwt import verify_jwt_token
from settings import settings

# Initialize router
chat_router = APIRouter()

# Initialize OpenAI client
client = OpenAI()
# client = OpenAI(api_key=settings.OPENAI_API_KEY)

@chat_router.get("/assistant", response_model=dict)
async def get_assistant_id(
    token_data: Dict = Depends(verify_jwt_token)
):
    """Get AI Assistant Id - currently returns a single assistant for all users"""
    user_id = token_data.get("uid")
    current_time = datetime.utcnow()
    return {
        "name": "Smart Document Assistant",
        "id": 1,
        "openai_assistant_id": settings.OPENAI_ASSISTANT_ID,
        "user_id": user_id,
        "created_at": current_time,
        "updated_at": current_time,
        "instructions": None,
        "metadata": None
    }

@chat_router.get("/thread")
async def get_thread_id(
    db: Session = Depends(get_db),
    token_data: Dict = Depends(verify_jwt_token)
):
    """Get thread Id of the current ongoing conversation"""
    user_id = token_data.get("uid")
    thread = db.query(Thread).filter(
        Thread.user_id == user_id
    ).order_by(Thread.created_at.desc()).first()
    
    if not thread:
        return {"thread_id": None}
    return thread

@chat_router.post("/thread", response_model=ThreadResponse)
async def create_thread(
    db: Session = Depends(get_db),
    token_data: Dict = Depends(verify_jwt_token)
):
    """Create new conversation thread"""
    user_id = token_data.get("uid")
    try:
        # Create thread in OpenAI
        openai_thread = client.beta.threads.create()
        
        # Create thread in database
        db_thread = Thread(
            openai_thread_id=openai_thread.id,
            user_id=user_id
        )
        db.add(db_thread)
        db.commit()
        db.refresh(db_thread)
        return db_thread
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@chat_router.delete("/thread/{thread_id}")
async def delete_thread(
    thread_id: int,
    db: Session = Depends(get_db),
    token_data: Dict = Depends(verify_jwt_token)
):
    """Delete conversation thread"""
    thread = db.query(Thread).filter(Thread.id == thread_id).first()
    if not thread or str(thread.user_id) != str(token_data.get("uid")):
        raise HTTPException(status_code=403, detail="Not authorized to access this resource")
    
    try:
        # Delete from OpenAI
        client.beta.threads.delete(thread_id=thread.openai_thread_id)
        # Delete from database
        db.delete(thread)
        db.commit()
        return {"status": "success", "message": "Thread deleted"}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@chat_router.post("/message/{thread_id}")
async def create_message(
    thread_id: int,
    message: MessageCreate,
    db: Session = Depends(get_db),
    token_data: Dict = Depends(verify_jwt_token)
):
    """Post a new message in the thread"""
    thread = db.query(Thread).filter(Thread.id == thread_id).first()
    if not thread or str(thread.user_id) != str(token_data.get("uid")):
        raise HTTPException(status_code=403, detail="Not authorized to access this resource")
    
    try:
        # Create message in OpenAI
        openai_message = client.beta.threads.messages.create(
            thread_id=thread.openai_thread_id,
            role="user",
            content=message.content
        )
        return {
            "id": openai_message.id,
            "content": message.content,
            "role": "user"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@chat_router.get("/stream/{thread_id}/{assistant_id}")
async def stream_chat(
    thread_id: int,
    assistant_id: str,
    db: Session = Depends(get_db),
    token_data: Dict = Depends(verify_jwt_token)
):
    """Stream chat message responses"""
    thread = db.query(Thread).filter(Thread.id == thread_id).first()
    if not thread or str(thread.user_id) != str(token_data.get("uid")):
        raise HTTPException(status_code=403, detail="Not authorized to access this resource")

    async def generate_chat_response():
        try:
            # Create a run with streaming
            with client.beta.threads.runs.create(
                thread_id=thread.openai_thread_id,
                assistant_id=assistant_id,
                stream=True
            ) as stream:
                for event in stream:
                    if event.event == "thread.message.delta" and event.data.delta.content:
                        text = event.data.delta.content[0].text.value
                        yield json.dumps({"content": text, "type": "content"})

                    if event.event == "thread.run.completed":
                        usage_data = {
                            "assistant_id": event.data.assistant_id,
                            "thread_id": event.data.thread_id,
                            "run_id": event.data.id,
                            "model": event.data.model,
                            "total_tokens": event.data.usage.total_tokens
                        }
                        # Report usage and yield None to signal completion
                        yield json.dumps({"type": "done", "usage": usage_data})
                        yield None

        except Exception as e:
            yield json.dumps({"type": "error", "error": str(e)})

    return EventSourceResponse(
        generate_chat_response(),
        media_type="text/event-stream"
    )
    

@chat_router.post("/feedback/{message_id}")
async def submit_feedback(
    message_id: str,
    feedback: FeedbackCreate,
    db: Session = Depends(get_db),
    token_data: Dict = Depends(verify_jwt_token)
):
    """Submit feedback for a message to OpenAI using the feedback API"""
    thread = db.query(Thread).filter(Thread.id == feedback.thread_id).first()
    if not thread or str(thread.user_id) != str(token_data.get("uid")):
        raise HTTPException(status_code=403, detail="Not authorized to access this resource")
    
    try:
        # Submit feedback to OpenAI using the feedback API
        client.beta.threads.messages.create_feedback(
            thread_id=thread.openai_thread_id,
            message_id=message_id,
            feedback_type="thumbs_up" if feedback.is_thumbs_up else "thumbs_down",
            comment=feedback.comment
        )
        
        return {"status": "success", "message": "Feedback submitted to OpenAI"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
