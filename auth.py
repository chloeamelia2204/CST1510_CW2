"""
auth.py - Week 9: register and log in from the terminal.

Passwords are hashed with bcrypt. Users are kept in DATA/users.txt, one per line: username,hash

Run it:  python auth.py
"""

from pathlib import Path # importing Path from pathlib to work with path files

import bcrypt # importing bcrypt to be able to hash passwords

import getpass # importing getpass to hide passwords when users enter them
max_attempts = 5 # setting the maximum number of wrong password attempts to 5

USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"


def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8") # encoding the password to bytes using UTF-8.
    salt = bcrypt.gensalt() # generating a random salt to hash the password
    hashed = bcrypt.hashpw(byte_password, salt) # hashing the password using the salt
    return hashed.decode("utf-8") #turning the hashed passwords back to text strings


def is_valid_hash(password, hashed): # The function accepts two parameters: the password and the hashed password
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8")) # checking if the entered password matches the stored hashed pasword


def user_exists(username, path=USERS_FILE):
    """True if this username is already in the file."""
    if not path.exists():
        return False # Returns false if the file does not exist
    with open(path, "r") as file: # opens and reads the users file
        for line in file: #looping through each line in the file
            stored_name, _ = line.strip().split(",", 1) # removes whitespaces and separates the username and the hashed password
            if stored_name.lower() == username.lower(): # converting to lowercase and comparing the entered username and stored username
                return True
    return False


def register_user(username, password, path=USERS_FILE):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip() # Removing surrounding whitespace from the username
    if username == "" or "," in username:
        return False, "Username cannot be empty or contain a comma."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if user_exists(username, path):
        return False, "That username is already taken."

    path.parent.mkdir(exist_ok=True) # creates the parent directory if it does not exist yet
    with open(path, "a") as file: #Opening the user file to append to it
        file.write(f"{username},{generate_hash(password)}\n") # Opening the user file to append to it
    return True, "Registered. You can log in now."


def login_user(username, password, path=USERS_FILE):
    """Check a username and password. Returns (True or False, a message)."""
    if path.exists():
        with open(path, "r") as file:
            for line in file:
                stored_name, stored_hash = line.strip().split(",", 1) # Removing surrounding whitespaces and separating the stored username from the password hash
                if stored_name.lower() == username.strip().lower():
                    if is_valid_hash(password, stored_hash): # Checking if the entered password matches the stored password hash
                        return True, "Welcome back!"
                    break
    return False, "Wrong username or password."      # the same message for both problems, on purpose


def main():
    """A small menu to try it out."""
    attempts = 0 #setting the sttempts to wrong passwords to 0
    while True:
        print("\n1. Register\n2. Log in\n3. Exit") #displays 3 options for the user to choose
        choice = input("> ") # ask the user to select from the options
        if choice == "3":
            print("Goodbye!") # goodbye messgae displayed if the user chose to exit
            break
        if choice in ("1", "2"): # If the user chooses to 1 or 2, they have to enter their username and password
            name = input("Username: ")
            password = getpass.getpass("Password: ") #getpass hides the password while it is being entered
            if choice == "1":
                ok, message = register_user(name, password) # display appropriate message if user wants to register
            else:
                ok, message = login_user(name, password) # display appropriate message if user wants to log in

                if not ok:
                    attempts += 1 # increasing attempts by 1 when wrong password is entered

                    if attempts >= max_attempts:
                        print("Too many failed attempts, account locked! Please try again later.")
                        break

                else:
                    attempts = 0 # attempts reset if correct password has been entered

            print(("OK: " if ok else "NO: ") + message)


if __name__ == "__main__":
    main()
