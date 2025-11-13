import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Notifications", page_icon="🔔", layout="wide")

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
.stApp { background: linear-gradient(135deg, #e0f7fa, #e8f5e9); }
.block-container { max-width:900px; margin:auto; padding:2rem; }
h1,h2,h3,h4,h5,h6,p,label,span,div { color:#004d40 !important; }
.alert-box { padding:15px; border-radius:12px; margin-bottom:15px; background-color:white; border-left:6px solid; box-shadow:0 2px 5px rgba(0,0,0,0.1);}
.red-border { border-color:#d32f2f; }
.orange-border { border-color:#fbc02d; }
.green-border { border-color:#388e3c; }
.alert-title { font-size:18px; font-weight:bold; }
.alert-expiry { color:#004d40; font-size:14px; }
.alert-loc { color:#004d40; font-size:13px; }
.stSuccess { background-color:#c8e6c9 !important; border-left:5px solid #388e3c !important; color:#004d40 !important;}
</style>
""", unsafe_allow_html=True)

st.title("🔔 Expiry Alerts")
st.caption("Stay informed about products nearing their expiry date.")

products = st.session_state.get("products", [])
if not products:
    st.info("No products available. Add items to start tracking 🥫")
    st.stop()

alerts = []
for p in products:
    exp = datetime.strptime(p["expiry"], "%Y-%m-%d").date()
    days = (exp - datetime.today().date()).days
    if days <= 5:
        alerts.append((p["name"], p["expiry"], p["location"], days))

if not alerts:
    st.success("✅ No urgent expiry reminders! All products are fresh 🍏")
else:
    for name, date, loc, d in alerts:
        if d < 0:
            color_class = "red-border"
            days_text = f"❌ Expired on {date}"
        elif d <= 2:
            color_class = "red-border"
            days_text = f"⚠ Expiring in {d} days ({date})"
        else:
            color_class = "orange-border"
            days_text = f"🕒 Expiring soon in {d} days ({date})"
        st.markdown(f"""
        <div class="alert-box {color_class}">
            <div class="alert-title">🛒 {name}</div>
            <div class="alert-expiry">{days_text}</div>
            <div class="alert-loc">📍 {loc}</div>
        </div>""", unsafe_allow_html=True)

if alerts:
    st.write("---")
    expiring_count = len([a for a in alerts if a[3] > 0])
    expired_count = len([a for a in alerts if a[3] <= 0])
    st.markdown(f"""
    <div style='background-color:white;padding:15px;border-radius:10px;border-left:5px solid #00796b;'>
        <b>📊 Summary:</b><br>
        🔸 Expiring Soon: <b style='color:#fbc02d'>{expiring_count}</b><br>
        🔴 Expired: <b style='color:#d32f2f'>{expired_count}</b>
    </div>""", unsafe_allow_html=True)