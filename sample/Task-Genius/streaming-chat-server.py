from fastapi import FastAPI, Response
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from asyncio import sleep

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def chat_generator():
    chat_messages   = ["Hello world", "this is", "a sample", "text to", "demonstrate breaking", "it into", "pairs of", "words."]

    for message in chat_messages:
        yield f"event:my_chat\ndata:{message}\n\n"
        await sleep(1) 
    yield f'event:my_close\ndata:chat closed\n\n'
    
@app.get("/chat")
async def chat():
    return StreamingResponse(chat_generator(), media_type="text/event-stream")  

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)        
    
    