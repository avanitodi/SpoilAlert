import streamlit as st
import pandas as pd
from datetime import datetime

# ------------------------
# ⚙ Page Config
# ------------------------
st.set_page_config(page_title="View Products", page_icon="📦", layout="wide")

# ------------------------
# 🔒 Protect Page
# ------------------------
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("app.py")

# ------------------------
# 💅 Match app.py UI
# ------------------------
st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #e0f7fa, #e8f5e9); }
.block-container { max-width:900px; margin:auto; padding:2rem; }
h1,h2,h3,h4,h5,h6,p,label,span,div { color:#004d40 !important; }

/* Cards */
.stContainer {
    background-color:white;
    padding:15px;
    border-radius:12px;
    box-shadow: 0px 2px 10px rgba(0,0,0,0.05);
    margin-bottom:15px;
}

/* Badges */
.badge-expired { color:#d32f2f; font-weight:bold; }
.badge-soon { color:#fbc02d; font-weight:bold; }
.badge-safe { color:#388e3c; font-weight:bold; }
</style>
""", unsafe_allow_html=True)

# ------------------------
# 🏷 Page Header
# ------------------------
st.title("📦 Stored Products")

# ------------------------
# 📦 Load Products
# ------------------------
products = st.session_state.get("products", [])
if not products:
    st.info("No products added yet. Add some from the *Add Product* page 🥫")
    st.stop()

df = pd.DataFrame(products)
df["expiry"] = pd.to_datetime(df["expiry"], errors="coerce")
df = df.dropna(subset=["expiry"])
df["days_left"] = (df["expiry"] - datetime.now()).dt.days

def get_status(days):
    if days < 0:
        return "Expired"
    elif days <= 5:
        return "Expiring Soon"
    return "Safe"

df["status"] = df["days_left"].apply(get_status)

# ------------------------
# 🧾 Product Cards
# ------------------------
for _, row in df.iterrows():
    if row["status"] == "Expired":
        badge = f"🟥 Expired {-row['days_left']} days ago"
        badge_class = "badge-expired"
    elif row["status"] == "Expiring Soon":
        badge = f"🟧 Expiring in {row['days_left']} days"
        badge_class = "badge-soon"
    else:
        badge = f"🟩 Fresh ({row['days_left']} days left)"
        badge_class = "badge-safe"

    with st.container():
        st.markdown(f"### 🛒 {row['name']}")
        st.markdown(f"📅 *Expiry Date:* {row['expiry'].date()}")
        st.markdown(f"📍 *Location:* {row.get('location', 'N/A')}")
        st.markdown(f"<span class='{badge_class}'>{badge}</span>", unsafe_allow_html=True)