from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import ChatMessage, AgentResponse
from agent import FoodOrderingAgent
from database import init_menu
from typing import Optional

app = FastAPI(title="Kababjees Food Ordering API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent
agent = FoodOrderingAgent()

@app.get("/")
def read_root():
    return {"message": "Kababjees Food Ordering API is running"}

@app.post("/chat", response_model=AgentResponse)
async def chat(message: ChatMessage):
    """Process chat message and return response"""
    try:
        result = agent.process_message(message.chat_id, message.message)
        return AgentResponse(
            response=result["response"],
            cart_items=result["cart_items"],
            total=result["total"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/menu")
async def get_menu():
    """Get the full menu"""
    menu = agent.get_menu()
    return {"menu": menu}

@app.get("/chat/history/{chat_id}")
async def get_chat_history(chat_id: str):
    """Get chat history for debugging/monitoring (optional endpoint)"""
    history = agent.get_chat_history(chat_id)
    return {"chat_id": chat_id, "history": history}

@app.on_event("shutdown")
async def shutdown_event():
    """Clear all chat sessions on shutdown"""
    agent.chat_sessions.clear()

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)