import os
import re
import docx2txt
import pdfplumber
import pandas as pd
import streamlit as st

# -------------------------------

# Skillset scoring dictionary
# -------------------------------
skillset_score = {
    'python': 2,
    'machine learning': 3,
    'recommendation system': 3,
    'pytorch': 2
}

regex = '(' + '|'.join(skillset_score.keys()) + ')'

# -------------------------------

# Regex patterns
# -------------------------------
email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
phone_pattern = r'(\+?\d{1,3}[-.\s]?)?(\d{10})'

# -------------------------------

# File extraction functions
# -------------------------------
def extract_txt_from_docx(path):
    return docx2txt.process(path)

def extract_txt_from_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
    return text

# -------------------------------

# Data extraction functions
# -------------------------------
def extract_email(text):
    emails = re.findall(email_pattern, text)
    return emails[0] if emails else None

def extract_phone(text):
    phones = re.findall(phone_pattern, text)
    phones = [''.join(p).strip() for p in phones if ''.join(p).strip()]
    return phones[0] if phones else None

# -------------------------------

# Resume parsing logic
# -------------------------------
def parse_resumes(uploaded_files):
    data = []

    for file in uploaded_files:
        text = ""

        try:
            if file.name.lower().endswith(".pdf"):
                with open(file.name, "wb") as f:
                    f.write(file.getbuffer())
                text = extract_txt_from_pdf(file.name)

            elif file.name.lower().endswith(".docx"):
                with open(file.name, "wb") as f:
                    f.write(file.getbuffer())
                text = extract_txt_from_docx(file.name)

        except Exception as e:
            st.error(f"Error processing {file.name}: {e}")

        if text.strip():
            email = extract_email(text)
            phone = extract_phone(text)
            skills = list(set(re.findall(regex, text.lower())))

            score = sum(skillset_score.get(skill, 0) for skill in skills)

            data.append({
                "File Name": file.name,
                "Email": email,
                "Phone": phone,
                "Skills": ", ".join(skills),
                "Score": score
            })

    df = pd.DataFrame(data)
    df = df.sort_values(by="Score", ascending=False).reset_index(drop=True)
    return df

# -------------------------------   

# Streamlit UI
# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="Resume Parser & Ranker",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------- CUSTOM CSS ----------
st.markdown("""
<style>

/* Background */
.stApp {
    background: radial-gradient(circle at top, #0f2027, #000000);
    color: #ffffff;
    font-family: 'Segoe UI', sans-serif;
}

/* Title */
.neon-title {
    text-align: center;
    font-size: 3rem;
    font-weight: 800;
    color: #00f5ff;
    text-shadow: 0 0 10px #00f5ff, 0 0 30px #00f5ff;
    margin-bottom: 10px;
}

/* Subtitle */
.subtitle {
    text-align: center;
    font-size: 1.1rem;
    color: #b0bec5;
    margin-bottom: 40px;
}

/* Upload Card */
.stFileUploader {
    background: rgba(255, 255, 255, 0.06);
    border-radius: 20px;
    padding: 35px;
    border: 1px solid rgba(0, 245, 255, 0.35);
    backdrop-filter: blur(14px);
    transition: all 0.35s ease;
    box-shadow: 0 0 20px rgba(0, 245, 255, 0.12);
}

/* Hover effect */
.stFileUploader:hover {
    transform: translateY(-6px) scale(1.01);
    box-shadow: 0 0 35px rgba(0, 245, 255, 0.6);
    border-color: #00f5ff;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #00f5ff, #00c6ff);
    color: black;
    border-radius: 14px;
    font-size: 1.05rem;
    font-weight: 700;
    padding: 0.65rem 1.8rem;
    border: none;
    transition: all 0.3s ease-in-out;
    box-shadow: 0 0 18px rgba(0, 245, 255, 0.55);
}

.stButton > button:hover {
    transform: scale(1.06);
    box-shadow: 0 0 35px rgba(0, 245, 255, 0.95);
}

/* Dataframe */
[data-testid="stDataFrame"] {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 14px;
    padding: 10px;
}

/* Download button */
.stDownloadButton > button {
    background: linear-gradient(90deg, #7cffcb, #00ff95);
    color: black;
    font-weight: 700;
    border-radius: 14px;
    box-shadow: 0 0 15px rgba(0, 255, 150, 0.6);
}

.stDownloadButton > button:hover {
    transform: scale(1.06);
    box-shadow: 0 0 30px rgba(0, 255, 150, 0.9);
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>

/* ===== Global ===== */
.block-container {
    padding-top: 2rem;
}

/* ===== File Uploader ===== */
section[data-testid="stFileUploader"] {
    border-radius: 16px;
    padding: 1rem;
}

/* ===== Mobile Fix ===== */
@media (max-width: 768px) {

    /* Reduce padding */
    .block-container {
        padding: 1rem !important;
    }

    /* Title */
    h1 {
        font-size: 1.6rem !important;
        text-align: center;
        line-height: 1.2;
    }

    /* Subtitle */
    p {
        font-size: 0.95rem !important;
        text-align: center;
    }

    /* File uploader full width */
    section[data-testid="stFileUploader"] {
        width: 100% !important;
    }

    /* Buttons full width */
    button {
        width: 100% !important;
    }

    /* Remove extra empty cards */
    div[data-testid="stVerticalBlock"] {
        gap: 0.7rem !important;
    }
}

</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown('<div class="neon-title">📄 Resume Parser & Ranker</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Upload resumes (PDF or DOCX) to extract details and rank candidates instantly.</div>',
    unsafe_allow_html=True
)

# ---------- UPLOAD ----------
uploaded_files = st.file_uploader(
    "📤 Upload Resume Files",
    type=["pdf", "docx"],
    accept_multiple_files=True
)

# ---------- ACTION ----------
if uploaded_files:
    if st.button("⚡ Parse Resumes"):
        with st.spinner("Parsing resumes..."):
            df = parse_resumes(uploaded_files)

        if not df.empty:
            st.success("✅ Parsing completed successfully!")
            st.dataframe(df, use_container_width=True)  

            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name="resume_ranking.csv",
                mime="text/csv"
            )
        else:
            st.warning("⚠️ No valid resume content found.")
