"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st # used to build websites using python
import re # used to check if a specific text is following a pattern
from app_model.db import connect_database #opens the connection to the database
from app_model.schema import create_user_table # creates a table if it does not already exists and store the users
from app_model.session import session #  stores who looged in and who logged out
from app_model.users import get_user, login_user, register_user, get_security, verify_security_answer, update_password # stores everything about the user


# Background colour
def set_background(): # a function that deals with background colour of the streamlit page
    
    """Changes the page's appearance by giving it a blue background and white rounded boxes around the forms"""
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(
                135deg,
                #D6F1F5,
                #83C5D1,
                #4299AD,
                #176B87,
                #0B3D5C
            );
            background-attachment: fixed;
        }

        [data-testid="stForm"] {
            background-color: rgba(255, 255, 255, 0.88);
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        }
        </style>
        """, unsafe_allow_html=True)



#password strength
def password_strength(password): # a function that defines the strength of our chosen password
    """Cecks the password strength against 5 rules and displays a strength bar with a message."""


    score = 0 # sets to 0 before checking strength against the 5 rules

    if len(password) >= 8:
        score += 1 # add one to score if password length is equal or greater than 8

    if any(char.isupper() for char in password):
        score += 1 # score +1 if at least one character is uppercase

    if any(char.islower() for char in password):
        score += 1 # score +1 if at least one character is lowercase

    if any(char.isdigit() for char in password):
        score += 1 # score +1 if at least one character is a number

    if any(not char.isalnum() for char in password):
        score += 1 # score +1 if at least one character is a symbol

    st.progress(score / 5) # shows a progress bar based on the 5 rules that were satisfied or not

    if score <= 2: # if 2 or less rules were satisfied
        st.error("Weak password") # displays red message about a weak password

    elif score == 3: # if only 3 rules were satisfied
        st.warning("Moderate password") # displays yellow message about a moderate password

    elif score == 4: # if 4 rules were satisfied
        st.success("Strong password") # displays green message about a strong password

    else: # if all 5 rules are satisfied
        st.success("Very strong password") # displays green message about a very strong password

    return score # sends the score back to the person calling the function

#sets the page configuration
st.set_page_config(page_title="CST1510 COVID-19 Dashboard", layout="wide") #uses full page width to show the title on the browser tab
session.init_session()

conn = connect_database() # opens the connection to the database
create_user_table(conn) # make sure the table exists


if st.session_state["logged_in"]: # Shows welcoming message if user is logged in and set up the background colour
    #will only run if logged_in = True
    # Customises the background colour
    st.markdown(f"""
    <h2>
        <span style='background-color: rgba(255, 255, 255, 0.9);
        color: #1A1A1A; padding: 10px 15px; border-radius: 10px;'>
            CST1510 Data App
        </span>
    </h2>

    <h3>
        <span style='background-color: rgba(255, 255, 255, 0.9);
        color: #1A1A1A; padding: 10px 15px; border-radius: 10px;'>
            Welcome, {st.session_state['username']}!
        </span>
    </h3>

    <p>
        <span style='background-color: rgba(255, 255, 255, 0.9);
        color: #1A1A1A; padding: 10px 15px; border-radius: 10px;'>
            Use the menu on the left: <b>Data</b>, <b>Dashboard</b> and <b>Manage</b>.
        </span>
    </p>
""", unsafe_allow_html=True)


    set_background()  #calls function set_background and sets the blue gradient background  

    #colours the left menu light blue
    st.markdown("""
        <style>
        [data-testid="stSidebar"] {
            background-color: #DCEBFA;
        }
        </style>
    """, unsafe_allow_html=True)


    st.success(f"You are logged in as {st.session_state['username']}.") # displays green logged in message with the username
    if st.button("Log out"):
        session.log_out() # adds log out button
        st.rerun() # whole page is rerunned every time a button is clicked

else: # for people who are not logged in, when logged_in = False
    set_background() #calls the function that paints the background blue
    show_register = st.session_state.get("show_register", False) # decides whether to show the register page



    if not show_register: # if the register page is not supposed to be shown

        # a don't have an account yet text shown in the middle of the page in bold dark grey text
        st.markdown(
          "<p style='text-align:center; color:#1A1A1A; "
          "font-size:16px; font-weight:600;'>"
          "Don't have an account yet?</p>",
           unsafe_allow_html=True
        )

        if st.button("Sign up", key="go_to_register"): # a sign up button that directs the user to the register page
           st.session_state["show_register"] = True # shows the register page, true is written into the drawer
           st.rerun()
        
        with st.form("login_form"): # shows the login form
            username = st.text_input("Username") # a textbox to enter the username
            password = st.text_input("Password", type="password") # shows dots for the password
            submitted = st.form_submit_button("Log in")

        # runs only after logged in button is clicked   
        if submitted:
            ok, message = login_user(conn, username, password) # ok is either True or False and a text message
            if ok:
                user = get_user(conn, username.strip()) #gets the user's row from the database
                session.log_in(user[1], user[3]) # the username and role stored/saved in the database
                st.rerun() # rerun the whole page
            else:
                st.error(message) # shows a red box with a problem

        if st.button("Forgot Password?"): # Button to be pressed if password is forgotten
            st.session_state["forgot_password"] = True # Starts the password recovery and shows the username box
            st.session_state["show_security_question"] = False # security question not showed yet
            st.session_state["show_reset_password"] = False # do not show the reset password yet
            st.rerun()


        if st.session_state.get("forgot_password", False): # shows the recovery step of the forgotten password only after forgot password is clicked

            # Asks user for username only
            reset_username = st.text_input("Enter your username", key="reset_username")
            if st.button("Continue"):

                #shows an error if box is empty
                if not reset_username.strip():
                    st.error("Please enter your username.")

                else:
                    # Looks for the security question of the user i the database
                    question = get_security(conn, reset_username.strip())
                    if question:
                        st.session_state["reset_username_saved"] = (reset_username.strip()) # remember which user's password is being reset
                        st.session_state["security_question"] = question # remembers which question to show
                        st.session_state["show_security_question"] = True # starts showing the security questions steps
                        st.rerun() # Restarts showing the question

                    else:
                        # error displayed in red if username is not found
                        st.error("Username NOT FOUND.")


        # Showing the security question
        if st.session_state.get("show_security_question", False):

            st.subheader("Security Verification") # The heading
            st.write(st.session_state["security_question"]) # Shows the saved question

            security_answer = st.text_input(
                "Enter your security answer",
                type="password",
                key="recovery_answer"
            ) # Asks for the answer which is hidden

            if st.button("Verify Answer"):
                if not security_answer.strip():
                    st.error("Please enter your security answer.") # shows error if theres no answer

                else: # checks the answer for that saved username

                    correct = verify_security_answer(
                        conn,
                        st.session_state["reset_username_saved"],
                        security_answer)

                    if correct: # shows reset password box if answer is correct

                        st.session_state["show_reset_password"] = True
                        st.rerun()

                    else:
                        st.error("Incorrect security answer.") # shows an error if answer is incorrect

        #reset the new password
        if st.session_state.get("show_reset_password", False): # Shows the new password steps if the answer to the question was correct

            st.subheader("Create a new password")

            new_password = st.text_input(
                "New password",
                type="password",
                key="reset_new_password") # Asks for a new password, which is hidden            

            # Displays the strength bar for the new typed password
            if new_password:
                score = password_strength(new_password)
            else:
                score = 0

            confirm_password = st.text_input(
                "Confirm new password",
                type="password",
                key="reset_confirm_password")            

            # Checks the strength of the passwords
            if st.button("Reset Password"):

                if len(new_password) < 8:
                    st.error("password must be at least 8 characters long. ")

                elif score < 4:
                    st.error("Please choose a stronger password.")

                elif new_password != confirm_password:
                    st.error("The passwords do not match.")

                else: # Updates the old password to the new one

                    ok, message = update_password(
                        conn,
                        st.session_state["reset_username_saved"],
                        new_password
                    )

                    if ok:

                        st.success("Password successfully updated!")
                        # Switches off the recovery steps
                        st.session_state["forgot_password"] = False
                        st.session_state["show_security_question"] = False
                        st.session_state["show_reset_password"] = False

                    else:
                        st.error(message) #Displays what the problem is

    # The register page
    else:
        #The register form that is checked only after the register button is clicked
        with st.form("register_form"):
            first_name = st.text_input("First name")
            last_name = st.text_input("Last name")
            email = st.text_input("Email Address")
            phone_number = st.text_input("Phone Number")
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            security_question = st.text_input("Choose a security question")
            security_answer = st.text_input("Your security answer", type="password")
            registered = st.form_submit_button("Register")

        # A button that directs the user to the login page
        if st.button("Already have an account? Log in", key="go_to_login"):
            st.session_state["show_register"] = False # Switches off the register page
            st.rerun() # Restart the login page

        if registered: # Runs after clicking resgister button

            if not first_name.strip() or not last_name.strip():
                st.error("Please enter your first and last name") # Error if last and first name are empty

            elif not first_name.replace(" ", "").replace("-", "").isalpha() or not last_name.replace(" ", "").replace("-", "").isalpha():
                st.error("First and last name must contain letters only") # Error if names have characters other than letters

            elif not re.match(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
                st.error("Please enter a valid email address") # The only accepted email format

            elif not phone_number.isdigit():
                st.error("Phone number can only contain digits") # Phone can only have digits

            elif not new_name.strip(): # Error for empty username
                st.error("Please choose a username")

            elif len(new_password) < 8:
                st.error("Password must be at leasr 8 characters long. ")
            elif new_password != confirm:
                st.error("The 2 passwords don't match")

            elif not security_answer.strip():
                st.error("Please provide a security answer")

            else:
                # Shows the strength bar and gives back the score
                score = password_strength(new_password)
                if score < 4:
                    st.error(
                        "Please choose a stronger password.")
                    
                else: # Saving the new user to the database

                    ok, message = register_user(
                        conn,
                        new_name.strip(),
                        new_password,
                        first_name.strip(),
                        last_name.strip(),
                        email.strip(),
                        phone_number.strip(),
                        security_question,
                        security_answer.strip())

                    if ok:
                        st.success(message)

                    else:
                        st.error(message)        
conn.close()