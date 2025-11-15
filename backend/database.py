from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

SQLALCHEMY_DATABASE_URL = "sqlite:///./kababjees.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class MenuItem(Base):
    __tablename__ = "menu_items"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    category = Column(String)
    price = Column(Float)
    description = Column(String)
    available = Column(Integer, default=1)

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(String)
    user_fullname = Column(String)
    user_address = Column(String)
    user_phonenumber = Column(String)
    total_amount = Column(Float)
    order_items = Column(String)  # JSON string of items
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="pending")

Base.metadata.create_all(bind=engine)

def init_menu():
    """Initialize menu items in database"""
    db = SessionLocal()
    
    # Check if menu already exists
    existing = db.query(MenuItem).first()
    if existing:
        db.close()
        return
    
    menu_items = [
        # Chicken Items
        {"name": "Zinger Burger", "category": "Burgers", "price": 450, "description": "Crispy chicken fillet with special sauce"},
        {"name": "Tower Burger", "category": "Burgers", "price": 550, "description": "Double chicken patty with cheese"},
        {"name": "Chicken Pieces (2pc)", "category": "Chicken", "price": 320, "description": "Original recipe fried chicken"},
        {"name": "Chicken Pieces (4pc)", "category": "Chicken", "price": 620, "description": "Original recipe fried chicken"},
        {"name": "Hot Wings (6pc)", "category": "Chicken", "price": 280, "description": "Spicy chicken wings"},
        {"name": "Chicken Strips (3pc)", "category": "Chicken", "price": 350, "description": "Crispy chicken strips"},
        
        # Wraps
        {"name": "Twister Wrap", "category": "Wraps", "price": 380, "description": "Chicken strips wrapped in tortilla"},
        {"name": "Zinger Wrap", "category": "Wraps", "price": 420, "description": "Zinger chicken in a wrap"},
        
        # Sides
        {"name": "Regular Fries", "category": "Sides", "price": 150, "description": "Crispy golden fries"},
        {"name": "Large Fries", "category": "Sides", "price": 200, "description": "Crispy golden fries"},
        {"name": "Coleslaw", "category": "Sides", "price": 120, "description": "Fresh coleslaw salad"},
        {"name": "Corn on the Cob", "category": "Sides", "price": 180, "description": "Grilled corn"},
        
        # Beverages
        {"name": "Soft Drink (Regular)", "category": "Beverages", "price": 100, "description": "Choice of Pepsi/7UP/Mirinda"},
        {"name": "Soft Drink (Large)", "category": "Beverages", "price": 150, "description": "Choice of Pepsi/7UP/Mirinda"},
        {"name": "Fresh Juice", "category": "Beverages", "price": 200, "description": "Orange/Apple juice"},
        {"name": "Water Bottle", "category": "Beverages", "price": 80, "description": "Mineral water"},
        
        # Deals
        {"name": "Value Deal 1", "category": "Deals", "price": 550, "description": "Zinger Burger + Fries + Drink"},
        {"name": "Family Deal", "category": "Deals", "price": 1850, "description": "4pc Chicken + 2 Burgers + 2 Fries + 2 Drinks"},
    ]
    
    for item in menu_items:
        db_item = MenuItem(**item)
        db.add(db_item)
    
    db.commit()
    db.close()

# Initialize menu on startup
init_menu()