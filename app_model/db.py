"""
db.py - Week 10: how the rest of the project connects to the database.
"""

import sqlite3 # Imported to manage SQLite database
from pathlib import Path # Imported to manage or create paths

#Defines the path to the database file
DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Open the database file (it is created if it does not exist) and return the connection."""
    path.parent.mkdir(exist_ok=True) # Creates directory if it does not already exist
    return sqlite3.connect(path) # Establish the connection to the database