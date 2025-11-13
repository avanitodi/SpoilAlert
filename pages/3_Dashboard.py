import streamlit as st
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt

# ------------------------
# ⚙ Page Config
# ------------------------
st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

# ------------------------
# 🔒 Protect Page
# ------------------------
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("app.py")

# ------------------------
# 💅 App.py UI Styling
# ------------------------
st.markdown("""
<style>
/* Background */
.stApp {
    background: linear-gradient(135deg, #e0f7fa, #e8f5e9);
}

/* Container max width */
.block-container {
    max-width: 900px;
    margin: auto;
    padding: 2rem;
}

/* Headings and text */
h1, h2, h3, h4, h5, h6, p, label, span, div {
    color: #004d40 !important;  /* dark green text */
}

/* Metric Cards */
div[data-testid="stMetricValue"] {
    color: #00796b !important;
    font-weight: bold;
}
div[data-testid="stMetricLabel"] {
    color: #004d40 !important;
}

/* Tables */
.stDataFrame {
    background-color: white !important;
    color: black !important;
    border-radius: 10px;
}

/* Success / Warning / Error boxes */
.stSuccess {
    background-color: #c8e6c9 !important;
    border-left: 5px solid #388e3c !important;
}
.stWarning {
    background-color: #fff9c4 !important;
    border-left: 5px solid #fbc02d !important;
}
.stError {
    background-color: #ffcdd2 !important;
    border-left: 5px solid #d32f2f !important;
}

/* Buttons */
.stButton>button {
    background-color: #00796b !important;
    color: white !important;
    border-radius: 10px;
    border: none;
}
.stButton>button:hover {
    background-color: #004d40 !important;
}
</style>
""", unsafe_allow_html=True)

# ------------------------
# 🏷 Page Header
# ------------------------
st.title("📊 Product Dashboard")
st.caption("A smart overview of your food inventory, expiry alerts, and freshness trends.")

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
# ⚠ Notification Panel
# ------------------------
st.subheader("⚠ Notification Panel")
alerts = df[df["status"] != "Safe"]

if alerts.empty:
    st.success("✅ All products are fresh — no expiries soon!")
else:
    for _, row in alerts.iterrows():
        if row["status"] == "Expired":
            st.error(f"❌ *{row['name']}* has expired!")
        else:
            st.warning(f"⚠ *{row['name']}* will expire in {row['days_left']} days.")

st.write("---")

# ------------------------
# 📊 Stats Overview
# ------------------------
col1, col2, col3 = st.columns(3)
col1.metric("📦 Total Products", len(df))
col2.metric("⚠ Expiring Soon (≤5 days)", len(df[df['status'] == 'Expiring Soon']))
col3.metric("❌ Expired", len(df[df['status'] == 'Expired']))

st.write("---")

# ------------------------
# 📈 Expiry Trend Chart
# ------------------------
st.subheader("📈 Days Left to Expiry (per product)")
fig, ax = plt.subplots(figsize=(9, 4))
df_sorted = df.sort_values("days_left", ascending=True).reset_index(drop=True)
ax.plot(df_sorted["name"], df_sorted["days_left"], marker="o", linewidth=2, color="#00796b", label="Days Left")

for i, d in enumerate(df_sorted["days_left"]):
    if d < 0:
        ax.plot(df_sorted["name"][i], d, "o", color="gray", label="Expired" if i == 0 else "")
    elif d <= 5:
        ax.plot(df_sorted["name"][i], d, "o", color="#fbc02d", label="Expiring Soon" if i == 0 else "")

ax.set_ylabel("Days Left", color="#004d40")
ax.set_xlabel("Product", color="#004d40")
ax.set_title("Expiry Countdown Trend", color="#004d40", fontsize=13)
ax.tick_params(axis='x', rotation=45, colors='#004d40')
ax.tick_params(axis='y', colors='#004d40')
ax.legend(facecolor="#e0f7fa", labelcolor='#004d40')
st.pyplot(fig)

st.write("---")

# ------------------------
# 🧾 Product Summary Table
# ------------------------
st.subheader("📋 Product Summary")
df_display = df[["name", "expiry", "location", "days_left", "status"]].rename(columns={
    "name": "Product",
    "expiry": "Expiry Date",
    "location": "Storage Location",
    "days_left": "Days Left",
    "status": "Status"
})
st.dataframe(df_display, use_container_width=True)