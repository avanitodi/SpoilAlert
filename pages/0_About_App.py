import streamlit as st

st.set_page_config(page_title="About | Food Expiry Tracker", page_icon="🍏", layout="wide")

# ------------------------
# 🌿 Light Theme Styling (match app.py)
# ------------------------
st.markdown("""
    <style>
    /* App background */
    .stApp {
        background: linear-gradient(135deg, #e0f7fa, #e8f5e9);
    }

    /* Limit content width */
    .block-container {
        max-width: 850px;
        margin: auto;
        padding: 2rem;
    }

    /* Headings, paragraph, and list items */
    h1, h2, h3, h4, h5, p, li {
        color: #004d40 !important;  /* dark green text matching app.py */
    }

    /* Buttons */
    .stButton>button {
        background-color: #00796b !important;
        color: white !important;
        border-radius: 10px;
        border: none;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #004d40 !important;
    }

    /* Input fields */
    .stTextInput>div>div>input {
        background-color: white !important;
        color: black !important;
        border-radius: 8px !important;
    }

    /* Success/info boxes */
    .stSuccess, .stInfo, .stWarning, .stError {
        color: black !important;
    }
    </style>
""", unsafe_allow_html=True)

# ------------------------
# 🔒 Protect Page
# ------------------------
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("app.py")

# ------------------------
# 🧾 About Section
# ------------------------
st.title("About Food Expiry Tracker")
st.markdown("""
### Keep your kitchen fresh and waste-free!

The *Food Expiry Tracker* helps you manage your groceries efficiently by:

- *Scanning expiry dates* directly from product labels using OCR (Optical Character Recognition).  
- *Notifying you before food expires*, so you can plan meals accordingly.  
- *Visualizing product lifespans* through interactive charts and expiry trend lines.  
- *Tracking all items* with location tags and expiry summaries.

> Stay organized, reduce waste, and make your kitchen smarter — one scan at a time!
""")

st.write("---")
st.info("Use the main page buttons to add products, view data, or check your dashboard.")