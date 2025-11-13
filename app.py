import streamlit as st
import json, os

st.set_page_config(page_title="Food Expiry Tracker", page_icon="🍏", layout="wide")

USER_FILE = "users.json"

def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as f:
            return json.load(f)
    return {}

def save_users(data):
    with open(USER_FILE, "w") as f:
        json.dump(data, f, indent=4)

users = load_users()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "email" not in st.session_state:
    st.session_state.email = ""
if "products" not in st.session_state:
    st.session_state.products = []

if not st.session_state.logged_in:
    st.title("🍏 Food Expiry Tracker")

    tab1, tab2 = st.tabs(["🔑 Login", "🆕 Sign Up"])

    with tab1:
        email = st.text_input("Email")
        pwd = st.text_input("Password", type="password")
        
        if st.button("Login ✅"):
            if email in users and users[email]["pass"] == pwd:
                st.session_state.logged_in = True
                st.session_state.email = email
                st.success("✅ Logged in successfully")
                st.rerun()
            else:
                st.error("❌ Incorrect email or password")

    with tab2:
        name = st.text_input("Full Name")
        new_email = st.text_input("New Email")
        new_pwd = st.text_input("Create Password", type="password")

        if st.button("Create Account 🎉"):
            if new_email in users:
                st.warning("⚠ Account exists")
            elif not name or not new_email or not new_pwd:
                st.warning("⚠ Fill all fields")
            else:
                users[new_email] = {"name": name, "pass": new_pwd}
                save_users(users)
                st.success("✅ Account created! Login now")

    st.stop()

# ========== After Login Layout ==========
with st.sidebar:
    st.header(f"👤 {users[st.session_state.email]['name']}")
    st.write("### Navigation")
    st.page_link("pages/3_Dashboard.py", label="📊 Dashboard")
    st.page_link("pages/1_Add_Product.py", label="➕ Add Product")
    st.page_link("pages/2_View_Products.py", label="📦 View Products")
    st.page_link("pages/4_Notifications.py", label="🔔 Notifications")
    
    if st.button("Logout 🚪"):
        st.session_state.logged_in = False
        st.rerun()

st.success("✅ Logged in — use sidebar to navigate")
