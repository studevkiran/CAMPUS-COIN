"""Migration script to add SettlementRequest table"""
from app import app
from models import db

with app.app_context():
    # Import model to ensure it's registered
    from models import SettlementRequest
    
    # Create the table
    db.create_all()
    print("✅ SettlementRequest table created successfully!")
