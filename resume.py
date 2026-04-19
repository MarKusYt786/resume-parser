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
    'javascript': 3,
    'pytorch': 2,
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

/* ---------- BACKGROUND ---------- */
.stApp {
    background: linear-gradient(135deg, #f5f7fa, #e4ecf7);
    color: #1c1c1c;
    font-family: 'Segoe UI', sans-serif;
}

/* ---------- TITLE ---------- */
.neon-title {
    text-align: center;
    font-size: 2.6rem;
    font-weight: 800;
    color: #0077ff;
    margin-bottom: 8px;
}

/* ---------- SUBTITLE ---------- */
.subtitle {
    text-align: center;
    font-size: 1.05rem;
    color: #555;
    margin-bottom: 30px;
}

/* ---------- UPLOAD CARD ---------- */
.stFileUploader {
    background: #ffffff;
    border-radius: 16px;
    padding: 25px;
    border: 1px solid #d0d7e2;
    transition: all 0.25s ease;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
}

/* Hover */
.stFileUploader:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.12);
}

/* ---------- BUTTON ---------- */
.stButton > button {
    background: #0077ff;
    color: white;
    border-radius: 10px;
    font-size: 1rem;
    font-weight: 600;
    padding: 0.6rem 1.5rem;
    border: none;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #005edb;
    transform: scale(1.03);
}

/* ---------- DATAFRAME ---------- */
[data-testid="stDataFrame"] {
    background: white;
    border-radius: 12px;
    padding: 10px;
    border: 1px solid #e0e0e0;
}

/* ---------- DOWNLOAD BUTTON ---------- */
.stDownloadButton > button {
    background: #00c853;
    color: white;
    font-weight: 600;
    border-radius: 10px;
}

.stDownloadButton > button:hover {
    background: #00a844;
    transform: scale(1.03);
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
