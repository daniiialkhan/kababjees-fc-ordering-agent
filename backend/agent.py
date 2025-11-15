import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from typing import Dict, Any, List, Optional
from database import SessionLocal, MenuItem, Order
from sqlalchemy.orm import Session

load_dotenv()

class FoodOrderingAgent:
    def __init__(self):
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        # Store chat sessions - each chat_id gets its own chat object
        self.chat_sessions: Dict[str, genai.ChatSession] = {}
        
    def get_or_create_chat(self, chat_id: str) -> genai.ChatSession:
        """Get existing chat session or create a new one"""
        if chat_id not in self.chat_sessions:
            # Get the full menu for the system prompt
            menu_text = self.get_menu()
            
            # System prompt for the agent
            system_instruction = f"""You are a helpful food ordering assistant for Kababjees Fried Chicken. 
            You help customers browse the menu, add items to their cart, edit their cart, and place orders.
            You maintain the cart entirely in the conversation context - no database cart storage needed.
            
            HERE IS OUR FULL MENU:
            {menu_text}
            
            You have access to these actions for the backend to execute:
            1. show_menu - Shows the full menu
            2. add_to_cart(item, qty) - Adds items to cart (you maintain it in context)
            3. update_cart_item(item, new_qty) - Updates quantity of an item in cart (set to 0 to remove)
            4. remove_from_cart(item) - Removes an item completely from cart
            5. place_order(fullname, address, phone, cart_items) - Places the final order with current cart items
            
            HOW TO ENTER CART_ITEMS:
            Use the following example as a template to enter cart_items when placing an order:
            [
				{{"item_name": "Zinger Burger", "quantity": 2, "price": 450}},
				{{"item_name": "Hot Wings (6pc)", "quantity": 1, "price": 280}}
			]
            
            Be friendly, helpful, and guide the customer through their order. Remember previous interactions in the conversation.
            When they want to add items, extract the item name and quantity from their message.
            When they want to edit cart items, help them update quantities or remove items.
            When they're ready to order, collect their full name, complete delivery address, and phone number.
            
            Always respond with a JSON object containing:
            {{
                "response": "your friendly response to the customer",
                "action": "none|show_menu|add_to_cart|update_cart_item|remove_from_cart|place_order",
                "params": {{}} // parameters for the action if needed
            }}
            
            For add_to_cart action, params should be: {{"item": "item name", "quantity": number}}
            For update_cart_item action, params should be: {{"item": "item name", "new_quantity": number}}
            For remove_from_cart action, params should be: {{"item": "item name"}}
            For place_order action, params should be: {{"fullname": "name", "address": "address", "phone": "phone"}}
            
            Remember the context of the conversation and maintain the cart state throughout the conversation."""
            
            # Create a new chat session with system instruction
            chat = self.model.start_chat(
                history=[
                    {"role": "user", "parts": [{"text": "System: " + system_instruction}]},
                    {"role": "model", "parts": [{"text": "Understood! I'm ready to help customers order from Kababjees Fried Chicken. I have the full menu memorized and will maintain conversation context while responding with JSON objects as specified."}]}
                ]
            )
            self.chat_sessions[chat_id] = chat
            
        return self.chat_sessions[chat_id]
    
    def clear_chat_session(self, chat_id: str):
        """Clear a chat session when order is placed or chat ends"""
        if chat_id in self.chat_sessions:
            del self.chat_sessions[chat_id]
        
    def get_menu(self) -> str:
        """Retrieve menu from database"""
        db = SessionLocal()
        items = db.query(MenuItem).filter(MenuItem.available == 1).all()
        
        menu_text = "🍗 KABABJEES FRIED CHICKEN MENU 🍗\n\n"
        
        categories = {}
        for item in items:
            if item.category not in categories:
                categories[item.category] = []
            categories[item.category].append(item)
        
        for category, items in categories.items():
            menu_text += f"===== {category.upper()} =====\n"
            for item in items:
                menu_text += f"• {item.name} - Rs. {item.price}\n"
                menu_text += f"  {item.description}\n\n"
        
        db.close()
        return menu_text
    
    def add_item_to_cart(self, chat_id: str, item: str, qty: int) -> str:
        """Validate item exists and return confirmation (cart is maintained in chat context)"""
        db = SessionLocal()
        
        # Find menu item (case-insensitive search)
        menu_item = db.query(MenuItem).filter(
            MenuItem.name.ilike(f"%{item}%")
        ).first()
        
        if not menu_item:
            db.close()
            return f"unsuccessful: Item '{item}' not found in menu"
        
        if qty <= 0:
            db.close()
            return "unsuccessful: Quantity must be greater than 0"
        
        db.close()
        return f"successful: Added {qty} x {menu_item.name} to cart"
    
    def update_cart_item(self, chat_id: str, item: str, new_qty: int) -> str:
        """Validate item exists and return confirmation (cart is maintained in chat context)"""
        db = SessionLocal()
        
        # Find menu item (case-insensitive search)
        menu_item = db.query(MenuItem).filter(
            MenuItem.name.ilike(f"%{item}%")
        ).first()
        
        if not menu_item:
            db.close()
            return f"unsuccessful: Item '{item}' not found in menu"
        
        if new_qty <= 0:
            db.close()
            return f"successful: Removed {menu_item.name} from cart"
        else:
            db.close()
            return f"successful: Updated {menu_item.name} to {new_qty}"
    
    def remove_from_cart(self, chat_id: str, item: str) -> str:
        """Validate item exists and return confirmation (cart is maintained in chat context)"""
        db = SessionLocal()
        
        # Find menu item (case-insensitive search)
        menu_item = db.query(MenuItem).filter(
            MenuItem.name.ilike(f"%{item}%")
        ).first()
        
        if not menu_item:
            db.close()
            return f"unsuccessful: Item '{item}' not found in menu"
        
        db.close()
        return f"successful: Removed {menu_item.name} from cart"
    
    def get_cart_items(self, chat_id: str) -> List[Dict]:
        """Get current cart items from chat history (maintained in context)"""
        # Extract cart items from the conversation context
        if chat_id not in self.chat_sessions:
            return []
        
        chat = self.chat_sessions[chat_id]
        
        # Parse cart items from chat history by looking for cart state messages
        # The Gemini model will maintain cart state in its responses
        # For now, return empty as cart is managed entirely by the model in context
        return []
    
    def clear_cart(self, chat_id: str):
        """Clear cart is now handled by clearing the chat session"""
        # Cart is maintained in chat context, so clearing is done via clear_chat_session
        pass
    
    def place_order(self, chat_id: str, user_fullname: str, user_address: str, user_phonenumber: str, cart_items: List[Dict] = None) -> str:
        """Place the order with cart items extracted from chat context"""
        if not user_fullname or not user_address or not user_phonenumber:
            return "order could not be placed: All fields (name, address, phone) are required"
        
        if not cart_items:
            cart_items = []
        
        if not cart_items:
            return "order could not be placed: Cart is empty"
        
        db = SessionLocal()
        
        try:
            # Calculate total from provided cart items
            total = sum(item.get("price", 0) * item.get("quantity", 0) for item in cart_items)
            
            # Create order
            order = Order(
                chat_id=chat_id,
                user_fullname=user_fullname,
                user_address=user_address,
                user_phonenumber=user_phonenumber,
                total_amount=total,
                order_items=json.dumps(cart_items)
            )
            db.add(order)
            db.commit()
            order_id = order.id
            
            # Clear chat session after successful order
            self.clear_chat_session(chat_id)
            
            return f"order placed: Order #{order_id} confirmed! Total: Rs. {total}"
            
        finally:
            db.close()
    
    def process_message(self, chat_id: str, message: str) -> Dict[str, Any]:
        """Process user message with Gemini chat session"""
        
        # Get or create chat session for this chat_id
        chat = self.get_or_create_chat(chat_id)
        
        full_message = f"User message: {message}"
        
        try:
            # Send message in the chat session - maintains conversation history
            response = chat.send_message(full_message)
            
            # Parse the response
            response_text = response.text
            
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                response_json = json.loads(json_match.group())
            else:
                # Fallback response
                response_json = {
                    "response": response_text,
                    "action": "none",
                    "params": {}
                }
            
            # Execute action based on response
            action = response_json.get("action", "none")
            params = response_json.get("params", {})
            
            if action == "show_menu":
                menu = self.get_menu()
                response_json["response"] = menu + "\n\n" + response_json.get("response", "")
                
            elif action == "add_to_cart":
                if "item" in params and "quantity" in params:
                    result = self.add_item_to_cart(chat_id, params["item"], params["quantity"])
                    if "successful" in result:
                        response_json["response"] += f"\n\n✅ {result}"
                    else:
                        response_json["response"] += f"\n\n❌ {result}"
                        
            elif action == "update_cart_item":
                if "item" in params and "new_quantity" in params:
                    result = self.update_cart_item(chat_id, params["item"], params["new_quantity"])
                    if "successful" in result:
                        response_json["response"] += f"\n\n✅ {result}"
                    else:
                        response_json["response"] += f"\n\n❌ {result}"
                        
            elif action == "remove_from_cart":
                if "item" in params:
                    result = self.remove_from_cart(chat_id, params["item"])
                    if "successful" in result:
                        response_json["response"] += f"\n\n✅ {result}"
                    else:
                        response_json["response"] += f"\n\n❌ {result}"
                        
            elif action == "place_order":
                if all(k in params for k in ["fullname", "address", "phone"]):
                    # Extract cart items from the message - the model should provide them
                    # or we'll ask for order confirmation
                    cart_items = params.get("cart_items", [])
                    result = self.place_order(
                        chat_id, 
                        params["fullname"], 
                        params["address"], 
                        params["phone"],
                        cart_items
                    )
                    response_json["response"] = f"🎉 {result}\n\nThank you for ordering from Kababjees!"
            
            return {
                "response": response_json.get("response", "I'm here to help with your order!"),
                "cart_items": [],
                "total": 0
            }
            
        except Exception as e:
            print(f"Error in agent: {e}")
            return {
                "response": "I apologize, but I encountered an error. Please try again or type 'menu' to see our offerings.",
                "cart_items": [],
                "total": 0
            }
    
    def get_chat_history(self, chat_id: str) -> List[Dict[str, str]]:
        """Get chat history for a session (optional utility method)"""
        if chat_id not in self.chat_sessions:
            return []
        
        chat = self.chat_sessions[chat_id]
        history = []
        
        for message in chat.history:
            history.append({
                "role": message.role,
                "text": message.parts[0].text if message.parts else ""
            })
        
        return history