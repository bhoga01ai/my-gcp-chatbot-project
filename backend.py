#!/usr/bin/env python3
"""
FastAPI Backend for Vertex AI Gemini Chatbot
Provides REST API endpoints for the React frontend
"""

from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from chatbot import load_history, save_history, format_for_model, MODEL, HISTORY_FILE

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(title="Vertex AI Chatbot API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class Message(BaseModel):
    role: str
    content: str
    timestamp: str

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    timestamp: str


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Vertex AI Chatbot API", "model": MODEL}


@app.get("/history")
async def get_history() -> List[Message]:
    """Get conversation history"""
    history = load_history()
    return [Message(**msg) for msg in history]


@app.delete("/history")
async def clear_history() -> Dict[str, str]:
    """Clear conversation history"""
    save_history([])
    return {"message": "History cleared"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Send a message and get AI response"""
    try:
        # Initialize Vertex AI client
        client = genai.Client()
        
        # Load current history
        history = load_history()
        
        # Add user message
        user_message = {
            'role': 'user',
            'content': request.message,
            'timestamp': datetime.now().isoformat()
        }
        history.append(user_message)
        
        # Format history for model
        formatted_history = format_for_model(history)
        
        # Generate response
        response = client.models.generate_content(
            model=MODEL,
            contents=formatted_history
        )
        
        # Add AI response to history
        ai_message = {
            'role': 'model',
            'content': response.text,
            'timestamp': datetime.now().isoformat()
        }
        history.append(ai_message)
        
        # Save updated history
        save_history(history)
        
        return ChatResponse(
            response=response.text,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
