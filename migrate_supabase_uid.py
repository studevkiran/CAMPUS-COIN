import os
import sqlite3


def migrate():
    db_path = 'instance/db.sqlite'
    if not os.path.exists(db_path):
        db_path = 'db.sqlite'

    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return

    print(f"Migrating database at: {db_path}")

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("PRAGMA table_info(user)")
        columns = [info[1] for info in cursor.fetchall()]

        if 'supabase_uid' not in columns:
            cursor.execute("ALTER TABLE user ADD COLUMN supabase_uid VARCHAR(80)")
            conn.commit()
            print("Added 'supabase_uid' column.")
        else:
            print("Column 'supabase_uid' already exists.")

        conn.close()
    except Exception as exc:
        print(f"Migration failed: {exc}")


if __name__ == '__main__':
    migrate()
