from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(prefix="/api/ai", tags=["AI Assistant"])
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

class ChatRequest(BaseModel):
    message: str
    context: str = "" 

@router.post("/chat")
def chat_with_ai(request: ChatRequest):
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system", 
                    "content": "You are an expert EV charging support assistant for Nepal. You help helpdesk agents troubleshoot issues with chargers and vehicles. Keep answers short, practical, and step-by-step. Do not make up error codes."
                },
                {"role": "user", "content": f"Context: {request.context}\n\nAgent Question: {request.message}"}
            ],
            model="openai/gpt-oss-20b", 
            temperature=0.3,
        )
        return {"response": chat_completion.choices[0].message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))