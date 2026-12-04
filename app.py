import streamlit as st
from matcher import analyze_texts, extract_text

st.set_page_config(page_title="Resume Match Analyzer", page_icon="🧭", layout="wide")
st.title("Resume and Job Description Matcher")
st.caption("A local NLP tool that compares resume wording with a job description and surfaces skill matches and gaps.")

with st.sidebar:
    st.header("How it works")
    st.write("The app uses TF-IDF text vectors and cosine similarity, then checks a built-in skill vocabulary. Your files are processed in this app session and are not saved by the project.")
    st.info("The score is a text-match signal, not a hiring probability or a judgment of candidate quality. Add a skill to your resume only if it reflects your real experience.")

left, right = st.columns(2)
with left:
    st.subheader("1. Add your resume")
    upload = st.file_uploader("Upload a resume", type=["pdf", "docx", "txt"])
    resume_text = ""
    if upload:
        try:
            resume_text = extract_text(upload.name, upload.getvalue())
            st.success(f"Read {len(resume_text):,} characters from {upload.name}")
        except Exception as exc:
            st.error(f"Could not read the file: {exc}")
    resume_text = st.text_area("Or paste resume text", value=resume_text, height=260, key="resume")

with right:
    st.subheader("2. Add the job description")
    job_text = st.text_area("Paste the full job description", height=340, key="job")

if st.button("Analyze match", type="primary", use_container_width=True):
    try:
        result = analyze_texts(resume_text, job_text)
        st.divider()
        st.subheader("Match overview")
        a, b, c = st.columns(3)
        a.metric("Content Match Score", f"{result['score']}%")
        b.metric("Text similarity", f"{result['similarity']}%")
        c.metric("Listed skill coverage", f"{result['coverage']}%" if result["coverage"] is not None else "No listed skills found")
        st.progress(result["score"] / 100)
        st.caption("Scores compare wording and detected skills only. They do not predict interview or hiring outcomes.")

        matched_col, gaps_col = st.columns(2)
        with matched_col:
            st.markdown("#### Skills found in both")
            if result["matched_skills"]:
                st.write(", ".join(result["matched_skills"]))
            else:
                st.write("No terms from the built-in skill list appeared in both texts.")
        with gaps_col:
            st.markdown("#### Job skills not found in the resume text")
            if result["missing_skills"]:
                st.write(", ".join(result["missing_skills"]))
                st.caption("These are review prompts, not recommendations to add skills you do not have.")
            else:
                st.write("No detected skill gaps from the built-in vocabulary.")

        with st.expander("Resume evidence for matched skills"):
            if result["evidence"]:
                for skill, snippet in result["evidence"].items():
                    st.markdown(f"**{skill}:** {snippet}")
            else:
                st.write("No short sentence-level evidence was found. Review the resume text manually.")
        with st.expander("Detected skills by category"):
            st.write("**Resume:**")
            st.json(result["resume_skills"])
            st.write("**Job description:**")
            st.json(result["job_skills"])
    except ValueError as exc:
        st.warning(str(exc))

st.divider()
st.caption("Runs locally with Streamlit. Scanned PDFs without selectable text need OCR before analysis. The built-in skill list is intentionally editable in matcher.py.")
