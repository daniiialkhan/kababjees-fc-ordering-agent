from pydantic import BaseModel
from typing import Optional, List

class ChatMessage(BaseModel):
    chat_id: str
    message: str

class AddToCartRequest(BaseModel):
    chat_id: str
    item: str
    quantity: int

class PlaceOrderRequest(BaseModel):
    chat_id: str
    user_fullname: str
    user_address: str
    user_phonenumber: str

class CartItemResponse(BaseModel):
    item_name: str
    quantity: int
    price: float

class AgentResponse(BaseModel):
    response: str
    cart_items: List[CartItemResponse] = []
    total: float = 0.0