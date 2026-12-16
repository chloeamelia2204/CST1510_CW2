"""
schema.py - Week 10: create the tables.
"""

# Create the users table with fields for account details and security information
def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            username          TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash     TEXT NOT NULL,
            role              TEXT DEFAULT 'user',
            first_name        TEXT,
            last_name         TEXT,
            email             TEXT,
            phone_number      TEXT,
            security_question TEXT,
            security_answer   TEXT
        )
    """)
# Retrieves the existing column names from the users table
    cur.execute("PRAGMA table_info(users)")
    existing_columns = [column[1] for column in cur.fetchall()]

    #defines the additional new columns that should be in the users table
    new_columns = {
        "first_name": "TEXT",
        "last_name": "TEXT",
        "email": "TEXT",
        "phone_number": "TEXT",
        "security_question": "TEXT",
        "security_answer": "TEXT"
    }

     # Add any missing columns to the existing users table
    for column, data_type in new_columns.items():
        if column not in existing_columns:
            cur.execute(f"ALTER TABLE users ADD COLUMN {column} {data_type}")

    conn.commit() # saves the changes to the database