import sqlite3
import os

def migrate():
    db_path = 'instance/db.sqlite'
    if not os.path.exists(db_path):
        # Fallback to root if not in instance
        db_path = 'db.sqlite'
        
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return

    print(f"Migrating database at: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if column exists
        cursor.execute("PRAGMA table_info(user)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if 'is_approved' not in columns:
            print("Adding 'is_approved' column...")
            # SQLite uses 0/1 for booleans
            cursor.execute("ALTER TABLE user ADD COLUMN is_approved BOOLEAN DEFAULT 0")
            
            # Set existing users to approved (1)
            print("Approving existing users...")
            cursor.execute("UPDATE user SET is_approved = 1")
            
            conn.commit()
            print("Migration successful.")
        else:
            print("Column 'is_approved' already exists.")
            
        conn.close()
    except Exception as e:
        print(f"Migration failed: {e}")

if __name__ == "__main__":
    migrate()
