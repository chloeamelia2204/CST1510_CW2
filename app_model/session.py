"""
session.py - Week 11: remember who is logged in. (st.session_state survives page reruns.)
"""

import streamlit as st # Import Streamlit for session state and page management

class SessionManager:

    def __init__(self):
        """Initialises the session values"""
        self.init_session()

    # Initialising the login details if they do not exist yet
    def init_session(self):
        """Make sure the three login values exist."""
        if "logged_in" not in st.session_state:
            st.session_state["logged_in"] = False
            st.session_state["username"] = ""
            st.session_state["role"] = ""

    # Updates the session with the logged in user details
    def log_in(self, username, role):
        """Store the login status, username and role in the session"""
        st.session_state["logged_in"] = True
        st.session_state["username"] = username
        st.session_state["role"] = role

    # Resets the session values as soon as the user logs out
    def log_out(self):
        """Clears the login details from the session"""
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""

    #Protect pages by checking whether the user is logged in
    def require_login(self):
        """Put this at the top of every page that needs a login. Logged out? The page stops here."""
        self.init_session()
        if not st.session_state["logged_in"]:
            st.warning("Please log in first: go to the Home page.")
            st.stop()
        # Displays the logged in username in the sidebar
        st.sidebar.write(f"Logged in as **{st.session_state['username']}**")

# creating the instance
session = SessionManager()