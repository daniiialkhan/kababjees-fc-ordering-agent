import chainlit as cl
import httpx
import uuid
import os
from typing import Dict

# Backend URL
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# Store chat sessions
sessions: Dict[str, str] = {}

@cl.on_chat_start
async def on_chat_start():
    """Initialize a new chat session"""
    # Generate unique chat ID for this session
    chat_id = str(uuid.uuid4())
    cl.user_session.set("chat_id", chat_id)
    
    # Welcome message
    welcome_msg = """🍗 **Welcome to Kababjees Fried Chicken!** 🍗

I'm your ordering assistant. I can help you:
- 📋 Browse our delicious menu
- 🛒 Add items to your cart
- 📦 Place your order for delivery

How can I help you today? You can start by saying:
- "Show me the menu"
- "I'd like to order a Zinger Burger"
- "Add 2 pieces of chicken to my cart"

What would you like to order today?"""
    
    await cl.Message(content=welcome_msg).send()

@cl.on_message
async def on_message(message: cl.Message):
    """Process user messages"""
    chat_id = cl.user_session.get("chat_id")
    
    if not chat_id:
        chat_id = str(uuid.uuid4())
        cl.user_session.set("chat_id", chat_id)
    
    # Show typing indicator
    async with cl.Step(name="Processing", type="run") as step:
        step.input = message.content
        
        try:
            # Send message to backend
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{BACKEND_URL}/chat",
                    json={
                        "chat_id": chat_id,
                        "message": message.content
                    }
                )
                response.raise_for_status()
                data = response.json()
            
            # Format response
            response_text = data["response"]
            
            # Add cart summary if items exist
            if data["cart_items"]:
                cart_summary = "\n\n📦 **Current Cart:**\n"
                for item in data["cart_items"]:
                    cart_summary += f"• {item['item_name']} x{item['quantity']} - Rs. {item['price'] * item['quantity']}\n"
                cart_summary += f"\n**Total: Rs. {data['total']}**"
                response_text += cart_summary
            
            step.output = response_text
            
        except httpx.HTTPStatusError as e:
            step.output = f"❌ Error communicating with server: {e.response.status_code}"
            response_text = "Sorry, I'm having trouble processing your request. Please try again."
        except Exception as e:
            step.output = f"❌ Error: {str(e)}"
            response_text = "Sorry, something went wrong. Please try again."
    
    # Send the response
    await cl.Message(content=response_text).send()

@cl.on_chat_end
async def on_chat_end():
    """Clean up when chat ends"""
    chat_id = cl.user_session.get("chat_id")
    if chat_id:
        # Optionally clear cart on backend
        try:
            async with httpx.AsyncClient() as client:
                await client.delete(f"{BACKEND_URL}/cart/{chat_id}")
        except:
            pass

if __name__ == "__main__":
    from chainlit.cli import run_chainlit
    run_chainlit(__file__)