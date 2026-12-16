"""
records.py - Week 10: your API data, stored in the 'records' table.

The table is created from raw.csv, so its columns are whatever your data has.
Each row can be found by its row_id (SQLite's built-in rowid).
"""

import pandas as pd # Imported for dataframes

TABLE = "records" # Variable containing name of the database table

# imports the contents of a CSV file into the database
def load_csv(conn, csv_path):
    """Copy a CSV file into the records table (replacing what was there). Returns the number of rows."""
    df = pd.read_csv(csv_path)
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(df) # transfers the DataFrame into an SQLite database table

# retrieves the names of all columns in the database table
def get_columns(conn):
    """The column names of the records table."""
    cur = conn.cursor()  # Create a cursor to execute SQL commands
    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")   # Retrieves the table structure without retrieving any of the rows
    return [column[0] for column in cur.description] # Return a list containing the names of all columns

 # Retrieve all records and include the row ID to identify each row
def get_all_records(conn):
    """Every row, as a table, with a row_id column at the front."""
    return pd.read_sql(f"SELECT rowid AS row_id, * FROM {TABLE}", conn)

# function counts the total number of records in the database
def count_records(conn):
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")
    return cur.fetchone()[0] # Retrieve and return the total count

# Check whether the specified column exists in the database
#Raise an error if column name is invalid
def _check_column(conn, column):
    """A ? can protect a value but not a column NAME, so names are checked against the real list."""
    if column not in get_columns(conn):
        raise ValueError(f"Unknown column: {column}")

# searches for records containing particular text in a selected column
def search_records(conn, column, text):
    """Rows where a column contains some text."""
    _check_column(conn, column)
    sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {column} LIKE ?"
    return pd.read_sql(sql, conn, params=(f"%{text}%",))

# Inserts a new row into the database and check if the provided columns exist in the database
def add_record(conn, values):
    """INSERT one row. 'values' is a dictionary {column: value}."""
    for column in values:
        _check_column(conn, column)
    names = ", ".join(values) # creates a string with the column names separated by comma
    marks = ", ".join("?" for _ in values) # Creates a placeholder for the values given
    cur = conn.cursor()
    cur.execute(f"INSERT INTO {TABLE} ({names}) VALUES ({marks})", tuple(values.values()))
    conn.commit()   # Save the changes to the database

# updates an existing value in a particular row
def update_record(conn, row_id, column, value):
    """UPDATE one value in one row. Returns how many rows changed (0 if the row_id does not exist)."""
    _check_column(conn, column)
    cur = conn.cursor()
    cur.execute(f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?", (value, row_id))
    conn.commit()
    return cur.rowcount


def delete_record(conn, row_id):
    """DELETE one row. Returns how many rows were deleted."""
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {TABLE} WHERE rowid = ?", (row_id,))
    conn.commit()
    return cur.rowcount