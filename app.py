import streamlit as st
import json
import uuid
import os
import sys

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import background as bg
bg.set_bg()

USER_DB = "users.json"

def load_users():
    if not os.path.exists(USER_DB):
        return {}
    with open(USER_DB, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USER_DB, "w") as f:
        json.dump(users, f, indent=4)

def generate_anon_id():
    return "ANON-" + str(uuid.uuid4())[:8]

users = load_users()

# ------------------ SESSION ------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "show_helpline" not in st.session_state:
    st.session_state.show_helpline = False

if "show_support" not in st.session_state:
    st.session_state.show_support = False

# ------------------ UI ------------------

st.set_page_config(page_title="Mental Health Platform", layout="centered")

st.title("🧠 Mental Health Support")

# Page state
if "page" not in st.session_state:
    st.session_state.page = "home"

# HELPLINE NUMBERS
HELPLINE_NUMBER = "+1-800-273-8255"
SUPPORT_EMAIL = "support@mentalhealthplatform.com"

# Function to display footer with helpline and support buttons
def display_footer():
    st.write("\n" * 1)
    st.divider()
    
    footer_col1, footer_col2, footer_col3 = st.columns([1, 1, 1])
    
    with footer_col1:
        if st.button("📞 Helpline", use_container_width=True, key=f"helpline_{st.session_state.page}"):
            st.session_state.show_helpline = not st.session_state.show_helpline
    
    with footer_col2:
        if st.button("💬 Support", use_container_width=True, key=f"support_{st.session_state.page}"):
            st.session_state.show_support = not st.session_state.show_support
    
    with footer_col3:
        if st.button("❓ About", use_container_width=True, key=f"about_{st.session_state.page}"):
            st.info("🧠 Mental Health Support Platform\n\nProviding anonymous mental health support and resources for everyone.")
    
    if st.session_state.show_helpline:
        st.info(f"📞 **Mental Health Helpline**\n\n**Call Now:** [{HELPLINE_NUMBER}](tel:{HELPLINE_NUMBER})\n\nAvailable 24/7 for support and guidance.")
    
    if st.session_state.show_support:
        st.info(f"💬 **Support Contact**\n\n**Email:** {SUPPORT_EMAIL}\n\nWe're here to help! Reach out anytime.")

# ------------------ HOME ------------------
if st.session_state.page == "home":
    st.write("Welcome! Please choose an option below 👇")

    st.write("\n" * 2)

    # CENTERED BUTTONS - CLOSER TOGETHER
    col1, col2, col3 = st.columns([1, 1.2, 1])

    with col2:
        btn_col1, btn_col2 = st.columns(2, gap="small")

        with btn_col1:
            if st.button("Login", use_container_width=True):
                st.session_state.page = "login"

        with btn_col2:
            if st.button("Sign Up", use_container_width=True):
                st.session_state.page = "signup"
    
    # Display footer
    display_footer()

# ------------------ SIGNUP ------------------
elif st.session_state.page == "signup":
    st.subheader("Create Account")

    username = st.text_input("Username", key="signup_user")
    password = st.text_input("Password", type="password", key="signup_pass")

    if st.button("Create Account"):
        if username in users:
            st.error("User already exists!")
        else:
            anon_id = generate_anon_id()
            users[username] = {
                "password": password,
                "anon_id": anon_id
            }
            save_users(users)

            st.success("Account created!")
            st.info(f"Your Anonymous ID: {anon_id}")

    if st.button("⬅ Back"):
        st.session_state.page = "home"
    
    # Display footer
    display_footer()

# ------------------ LOGIN ------------------
elif st.session_state.page == "login":
    st.subheader("Login")

    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")

    if st.button("Login Now"):
        if username in users and users[username]["password"] == password:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.anon_id = users[username]["anon_id"]
            st.success("Login successful!")
        else:
            st.error("Invalid credentials")

    if st.button("⬅ Back"):
        st.session_state.page = "home"
    
    # Display footer
    display_footer()

# ------------------ DASHBOARD ------------------
if st.session_state.logged_in:
    st.subheader("Welcome 🎉")
    st.write(f"Anonymous ID: {st.session_state.anon_id}")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.experimental_rerun()
    
    # Display footer on dashboard
    display_footer()