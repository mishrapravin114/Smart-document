# Smart Document API

A simplified FastAPI application for document chat interactions using OpenAI's Assistant API.

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and fill in your configuration:
```bash
cp .env.example .env
```

4. Run the application:
```bash
python main.py
```

The API will be available at `http://localhost:9000`

## API Endpoints

- `POST /api/v1/chat/threads` - Create a new chat thread
- `GET /api/v1/chat/threads/{thread_id}` - Get thread details
- `POST /api/v1/chat/threads/{thread_id}/messages` - Send a message
- `GET /api/v1/chat/threads/{thread_id}/stream` - Stream chat responses

## Project Structure

- `main.py` - Application entry point and configuration
- `models.py` - SQLAlchemy database models
- `schemas.py` - Pydantic schemas for request/response validation
- `routes.py` - API endpoints and business logic
