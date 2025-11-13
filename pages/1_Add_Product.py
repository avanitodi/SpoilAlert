import streamlit as st
import easyocr
import re
from datetime import datetime
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
import numpy as np

# ------------------------
# 🌿 Match app.py styling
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
    .stTextInput>div>div>input, .stDateInput>div>div>input {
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
# 📦 Add Product UI
# ------------------------
st.title("📦 Add Product (OCR Scan)")

uploaded_img = st.file_uploader("Upload product label image", type=["jpg", "jpeg", "png"])

# Try to import dateutil if available
try:
    from dateutil import parser as dateparser
    DATEUTIL_AVAILABLE = True
except Exception:
    DATEUTIL_AVAILABLE = False

# -------------------------
# Image preprocessing
# -------------------------
def preprocess_image(pil_img):
    img = pil_img.convert("RGB")
    gray = ImageOps.grayscale(img)
    w, h = gray.size
    if max(w, h) < 1000:
        scale = 1000 / max(w, h)
        gray = gray.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    enhancer = ImageEnhance.Contrast(gray)
    gray = enhancer.enhance(1.8)
    gray = gray.filter(ImageFilter.SHARPEN)
    return gray

# -------------------------
# Date extraction utils
# -------------------------
DATE_CANDIDATE_REGEX = re.compile(
    r"""(?:
      \b\d{1,2}[\/\-\.\s]\d{1,2}[\/\-\.\s]\d{2,4}\b |
      \b\d{4}[\/\-\.\s]\d{1,2}[\/\-\.\s]\d{1,2}\b |
      \b\d{1,2}\s?(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*[,\s\.]?\s?\d{2,4}\b |
      \b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s\d{1,2}[,\s]\s?\d{2,4}\b |
      \b\d{1,2}(?:st|nd|rd|th)?\s(?:of\s)?(?:January|February|March|April|May|June|July|August|September|October|November|December)\s\d{4}\b |
      \b[A-Za-z]{3}\s?\d{1,2}\s?\d{2,4}\b |
      \b\d{1,2}[A-Za-z]{3}\d{2,4}\b |
      \b\d{8}\b
    )""",
    flags=re.IGNORECASE | re.VERBOSE,
)

CLEANUP_SUBS = [
    (r"[lI]\.", "/"),
    (r"\bO\b", "0"),
    (r"[^\dA-Za-z\/\-\., ]", " "),
    (r"\s{2,}", " "),
]

FALLBACK_FORMATS = [
    "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d.%m.%Y",
    "%d/%m/%y", "%d-%m-%y", "%d.%b.%Y", "%d %b %Y",
    "%d %B %Y", "%b %d %Y", "%B %d %Y",
    "%d%b%Y", "%d%b%y", "%Y%m%d"
]

def clean_text_for_dates(text):
    for pattern, repl in CLEANUP_SUBS:
        text = re.sub(pattern, repl, text)
    return text.strip()

def parse_candidate_date(candidate):
    s = candidate.strip()
    s = re.sub(r"[,\s]+$", "", s)
    if DATEUTIL_AVAILABLE:
        try:
            dt = dateparser.parse(s, dayfirst=True, fuzzy=True, default=datetime(1900,1,1))
            if dt:
                return dt.date()
        except:
            pass
    for fmt in FALLBACK_FORMATS:
        try:
            dt = datetime.strptime(s, fmt)
            return dt.date()
        except:
            pass
    compact = re.sub(r"[\s\.-\/]", "", s)
    if compact.isdigit() and len(compact) in [6,8]:
        for fmt in ("%Y%m%d","%d%m%Y","%d%m%y","%y%m%d"):
            try:
                return datetime.strptime(compact, fmt).date()
            except:
                pass
    return None

def extract_dates_from_text(text):
    cleaned = clean_text_for_dates(text)
    candidates = DATE_CANDIDATE_REGEX.findall(cleaned)
    parsed_dates = []
    for c in candidates:
        if isinstance(c, tuple):
            c = " ".join([p for p in c if p])
        parsed = parse_candidate_date(c)
        if parsed:
            parsed_dates.append(parsed)
    if not parsed_dates:
        return None
    today = datetime.now().date()
    future = sorted([d for d in parsed_dates if d >= today])
    return future[0] if future else sorted(parsed_dates)[-1]

# -------------------------
# OCR + UI
# -------------------------
if uploaded_img:
    img = Image.open(uploaded_img)
    st.image(img, caption="Uploaded Image (original)", width=300)

    st.write("🔍 Preprocessing image for better OCR...")
    prepped = preprocess_image(img)
    st.image(prepped, caption="Preprocessed Image (for OCR)", width=300)

    st.write("🔍 Running OCR...")
    reader = easyocr.Reader(["en"])
    result = reader.readtext(np.array(prepped), detail=0, paragraph=False)
    extracted_text = " ".join(result)

    st.write("📄 OCR Output:")
    st.code(extracted_text)

    expiry_guess = extract_dates_from_text(extracted_text)

    st.write("---")
    st.subheader("✏ Edit & Save Details")

    suggested_name = ""
    if result:
        suggested_name = re.sub(r"\d{2,4}[\/\-\.\dA-Za-z]*", "", result[0]).strip()
        if len(suggested_name) < 2:
            suggested_name = " ".join(extracted_text.split()[:3])

    prod_name = st.text_input("Product Name", value=suggested_name)
    expiry_date = st.date_input("Expiry Date", value=expiry_guess if expiry_guess else datetime.now().date())
    location = st.text_input("Storage Location (optional)", "Main Shelf")

    if st.button("✅ Save Product", use_container_width=True):
        if "products" not in st.session_state:
            st.session_state.products = []
        st.session_state.products.append({
            "name": prod_name,
            "expiry": str(expiry_date),
            "location": location
        })
        st.success("✅ Product saved successfully!")
else:
    st.info("Upload a product image to scan expiry 🥫🤖")