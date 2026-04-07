import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

from resume_parser import extract_resume_text
from utils import clean_text
from similarity_model import calculate_similarity
from skill_extractor import extract_skills

# ---------------- LOGIN SYSTEM ---------------- #

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("🔐 Login to Resume Screener")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == "admin" and password == "1234":
            st.session_state.logged_in = True
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid credentials")

    st.stop()

# ---------------- MAIN APP ---------------- #

st.title("📄 AI Resume Screening System")
st.write("Upload resumes and get AI-based ranking 📊")

# Load skills
with open("skills.txt", "r") as f:
    skills_list = [line.strip() for line in f.readlines()]

# Job Description input
job_description = st.text_area("Enter Job Description")

# Upload resumes
uploaded_files = st.file_uploader("Upload Resumes", accept_multiple_files=True)

results = []

if uploaded_files and job_description:
    for file in uploaded_files:
        # Extract text
        resume_text = extract_resume_text(file)

        # Clean text
        cleaned_resume = clean_text(resume_text)
        cleaned_jd = clean_text(job_description)

        # Similarity
        score = calculate_similarity(cleaned_resume, cleaned_jd)

        # Skills extraction
        skills = extract_skills(cleaned_resume, skills_list)

        results.append({
            "Candidate": file.name,
            "Score": score,
            "Skills": ", ".join(skills)
        })

    # Convert to DataFrame
    df = pd.DataFrame(results)

    # Sort by score
    df = df.sort_values(by="Score", ascending=False)

    st.subheader("📊 Candidate Ranking")
    st.dataframe(df)

    # ---------------- DOWNLOAD BUTTON ---------------- #
    csv = df.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="📥 Download Results",
        data=csv,
        file_name="resume_ranking.csv",
        mime="text/csv"
    )

    st.divider()

    # ---------------- GRAPH ---------------- #
    st.subheader("📈 Score Visualization")

    fig, ax = plt.subplots()

    ax.barh(df["Candidate"], df["Score"])
    ax.set_xlabel("Score")
    ax.set_ylabel("Candidate")
    ax.invert_yaxis()

    st.pyplot(fig)