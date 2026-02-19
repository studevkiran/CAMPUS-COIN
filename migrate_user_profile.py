import sqlite3
import os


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

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='user_profile'")
        exists = cursor.fetchone()

        if not exists:
            print("Creating 'user_profile' table...")
            cursor.execute(
                """
                CREATE TABLE user_profile (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL UNIQUE,
                    full_name VARCHAR(150) NOT NULL,
                    register_number VARCHAR(100),
                    course VARCHAR(50),
                    department VARCHAR(100),
                    employee_id VARCHAR(100),
                    shop_name VARCHAR(150),
                    owner_name VARCHAR(150),
                    mobile_number VARCHAR(20) NOT NULL,
                    email VARCHAR(150) NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES user(id)
                )
                """
            )

            print("Backfilling profile rows for existing users...")
            cursor.execute("SELECT id, username, role FROM user")
            users = cursor.fetchall()

            for user_id, username, role in users:
                course = 'bca' if role == 'student' else None
                register_number = f"AUTO-{user_id}" if role == 'student' else None
                email = f"{username.lower().replace(' ', '')}@campus.edu"
                mobile = '0000000000'

                cursor.execute(
                    """
                    INSERT INTO user_profile (user_id, full_name, register_number, course, department, employee_id, shop_name, owner_name, mobile_number, email)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (user_id, username, register_number, course, None, None, None, None, mobile, email)
                )

            conn.commit()
            print("Migration successful.")
        else:
            print("Table 'user_profile' already exists. Checking missing columns...")
            cursor.execute("PRAGMA table_info(user_profile)")
            columns = [row[1] for row in cursor.fetchall()]

            new_columns = [
                ('department', 'VARCHAR(100)'),
                ('employee_id', 'VARCHAR(100)'),
                ('shop_name', 'VARCHAR(150)'),
                ('owner_name', 'VARCHAR(150)')
            ]

            added_any = False
            for col_name, col_type in new_columns:
                if col_name not in columns:
                    cursor.execute(f"ALTER TABLE user_profile ADD COLUMN {col_name} {col_type}")
                    print(f"Added column: {col_name}")
                    added_any = True

            if added_any:
                conn.commit()
                print("Column migration successful.")
            else:
                print("No column changes needed.")

        conn.close()
    except Exception as e:
        print(f"Migration failed: {e}")


if __name__ == "__main__":
    migrate()
