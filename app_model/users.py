"""
users.py - Week 10: everything about users, now stored in the database.

generate_hash and is_valid_hash are the Week 9 functions, unchanged.
register_user and login_user keep the same shape: they return (True or False, message).
"""


import sqlite3 #Imported for database operations
import bcrypt # Imported for password hashing


 # Converts the password into bytes, generate a salt and create its bcrypt hash
def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")

 # Compares the entered password with the stored bcrypt hash
def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# SQL: create, read, update, delete
# Inserts a new user's account details into the database
def add_user(conn, username, password_hash, role="user", first_name = None, last_name = None, email = None, phone_number = None, security_question = None, security_answer = None):
    """INSERT one user. Raises sqlite3.IntegrityError if the username is taken."""
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO users (username, password_hash, role, first_name, last_name, email, phone_number, security_question, security_answer) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (username, password_hash, role, first_name, last_name, email, phone_number, security_question, security_answer),
    )
    conn.commit()

# Retrieves the details about a user that matches the specified username
def get_user(conn, username):
    """SELECT one user: (id, username, password_hash, role and return all the stored details), or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()

# Retrieve all user records from the database
def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()

# Updates the role of that specified user
def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()

# Deletes the user matching that specified username
def delete_user(conn, username):
    """DELETE one user. (Without the WHERE it would delete everybody!)"""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()


# ---- register and log in (Week 9, now using the database) --------------------

def register_user(conn, username, password, first_name, last_name, email, phone_number, security_question, security_answer):
    """Add a new user. Returns (True or False, a message)."""
    
    # Validating  the username and password before creating the account
    username = username.strip()
    if username == "":
        return False, "Username cannot be empty."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    # Creates the account and handle any duplicate usernames
    try:
        add_user(conn, username, generate_hash(password), first_name = first_name, last_name = last_name, email = email, phone_number = phone_number, security_question = security_question, security_answer = security_answer)
    except sqlite3.IntegrityError:          # the UNIQUE rule on username
        return False, "That username is already taken."
    return True, "Registered. You can log in now."

# Retrieves the user and verify if the entered password match the stored hash
def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    user = get_user(conn, username.strip())
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"
    return False, "Wrong username or password."      # same message for both problems

# Retrieve the security question for the user
def get_security(conn, username):
    cur = conn.cursor()
    cur.execute(
        "SELECT security_question FROM users WHERE username = ?",
        (username,)
    )
    result = cur.fetchone()

    if result:
        return result[0]

    return None

# Retrieves and compares the stored security answer to the answer the user enters
def verify_security_answer(conn, username, answer):
    cur = conn.cursor()
    cur.execute(
        "SELECT security_answer FROM users WHERE username = ?",
        (username,)
    )
    result = cur.fetchone()

    if result and result[0].strip().casefold() == answer.strip().casefold():
        return True

    return False


def update_password(conn, username, new_password):
    # Generates a new password hash before updating the database
    password_hash = generate_hash(new_password)

    # Updates the user's password hash 
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET password_hash = ? WHERE username = ?",
        (password_hash, username)
    )
    conn.commit()

    # returns either success or failure message
    if cur.rowcount > 0:
        return True, "Password successfully updated."

    return False, "User not found."

# Checks whether the previous users file exists
def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    if not path.exists():
        return 0
    added = 0
    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1)
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1
    return added