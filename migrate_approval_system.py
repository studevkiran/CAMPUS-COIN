"""
Database Migration Script: Add Coin Request and Competition Approval System
This script adds:
1. CoinRequest table for lecturer coin requests
2. Approval fields to Competition table
3. Coin reward fields to Competition table
"""

import sys
import os

# Add parent directory to path to import models
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db
from models import User, Competition, NFT, CoinRequest, AuditLog
from datetime import datetime

def migrate_database():
    """Apply database migrations"""
    with app.app_context():
        print("Starting database migration...")
        
        try:
            # Create all tables (this will create CoinRequest if it doesn't exist)
            db.create_all()
            print("✓ Created new tables (CoinRequest)")
            
            # Check if Competition table needs migration
            # We'll try to add columns if they don't exist
            from sqlalchemy import text
            
            # Check database type (SQLite or PostgreSQL)
            db_url = str(db.engine.url)
            is_postgres = 'postgresql' in db_url
            
            print(f"Database type: {'PostgreSQL' if is_postgres else 'SQLite'}")
            
            # Add columns to Competition table if they don't exist
            columns_to_add = [
                ('approval_status', 'VARCHAR(20)', 'PENDING'),
                ('approved_by', 'INTEGER', 'NULL'),
                ('approved_at', 'TIMESTAMP', 'NULL'),
                ('approval_notes', 'TEXT', 'NULL'),
                ('coin_pool', 'INTEGER', '0'),
                ('coin_reward_first', 'INTEGER', '0'),
                ('coin_reward_second', 'INTEGER', '0'),
                ('coin_reward_third', 'INTEGER', '0'),
                ('coin_reward_participation', 'INTEGER', '0'),
            ]
            
            for col_name, col_type, default_val in columns_to_add:
                try:
                    # Check if column exists
                    result = db.session.execute(text(f"SELECT {col_name} FROM competition LIMIT 1"))
                    print(f"  Column '{col_name}' already exists")
                except Exception as e:
                    # Column doesn't exist, add it
                    print(f"  Adding column '{col_name}'...")
                    
                    if is_postgres:
                        # PostgreSQL syntax
                        alter_query = f"ALTER TABLE competition ADD COLUMN {col_name} {col_type}"
                        if default_val != 'NULL':
                            alter_query += f" DEFAULT {default_val if col_type == 'INTEGER' else f\"'{default_val}'\"}"
                    else:
                        # SQLite syntax
                        alter_query = f"ALTER TABLE competition ADD COLUMN {col_name} {col_type}"
                        if default_val != 'NULL':
                            alter_query += f" DEFAULT {default_val if col_type == 'INTEGER' else f\"'{default_val}'\"}"
                    
                    db.session.execute(text(alter_query))
                    db.session.commit()
                    print(f"  ✓ Added column '{col_name}'")
            
            # Update existing competitions to have PENDING approval status if status is 'active'
            print("\nUpdating existing competitions...")
            competitions = Competition.query.filter_by(status='active').all()
            for comp in competitions:
                if not hasattr(comp, 'approval_status') or comp.approval_status is None:
                    comp.approval_status = 'PENDING'
            
            db.session.commit()
            print(f"✓ Updated {len(competitions)} existing competitions")
            
            # Create audit log entry
            audit_log = AuditLog(
                user_id=None,  # System action
                action="DATABASE_MIGRATION",
                details="Added CoinRequest table and Competition approval fields",
                timestamp=datetime.utcnow()
            )
            db.session.add(audit_log)
            db.session.commit()
            print("\n✓ Migration completed successfully!")
            
            # Print summary
            print("\n" + "="*60)
            print("MIGRATION SUMMARY")
            print("="*60)
            print(f"CoinRequest table: Created")
            print(f"Competition table: Added 9 new columns")
            print(f"  - approval_status, approved_by, approved_at, approval_notes")
            print(f"  - coin_pool, coin_reward_first, coin_reward_second")
            print(f"  - coin_reward_third, coin_reward_participation")
            print(f"Existing competitions: {len(competitions)} updated")
            print("="*60)
            
        except Exception as e:
            print(f"\n✗ Migration failed: {str(e)}")
            print("Rolling back...")
            db.session.rollback()
            raise

if __name__ == '__main__':
    print("="*60)
    print("DATABASE MIGRATION: Coin Request & Competition Approval")
    print("="*60)
    print()
    
    response = input("This will modify the database structure. Continue? (yes/no): ")
    if response.lower() in ['yes', 'y']:
        migrate_database()
    else:
        print("Migration cancelled.")
