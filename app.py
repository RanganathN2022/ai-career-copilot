import streamlit as st
from utils.parser import extract_text_from_pdf
from utils.agent import analyze_resume

# PDF
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title="AI Career Copilot", page_icon="🤖")

st.title("🤖 AI Career Copilot")

# -------------------------------
# 📄 PDF GENERATION FUNCTION
# -------------------------------
def generate_pdf(result):
    file_path = "report.pdf"
    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()

    content = []

    content.append(Paragraph(f"Resume Score: {result['score']}", styles["Normal"]))
    content.append(Paragraph(f"Missing Skills: {result['missing_skills']}", styles["Normal"]))
    content.append(Paragraph(f"Suggestions: {result['suggestions']}", styles["Normal"]))
    content.append(Paragraph(f"Interview Questions: {result['interview_questions']}", styles["Normal"]))

    doc.build(content)
    return file_path


# -------------------------------
# 📤 INPUT SECTION
# -------------------------------
uploaded_file = st.file_uploader("📄 Upload Resume (PDF)", type="pdf")
job_desc = st.text_area("📝 Paste Job Description")

# -------------------------------
# 🔍 ANALYZE BUTTON
# -------------------------------
if st.button("🔍 Analyze"):

    if uploaded_file and job_desc:
        with st.spinner("Analyzing... Please wait ⏳"):

            resume_text = extract_text_from_pdf(uploaded_file)
            result = analyze_resume(resume_text, job_desc)

        st.success("✅ Analysis Complete!")

        # -------------------------------
        # 📊 DISPLAY RESULTS
        # -------------------------------
        st.subheader("📊 Resume Analysis")

        # Score
        st.metric("Resume Score", result["score"])

        # Missing Skills
        st.markdown("### ❌ Missing Skills")
        if isinstance(result["missing_skills"], str):
            skills = result["missing_skills"].split(",")
        else:
            skills = result["missing_skills"]

        for skill in skills:
            st.write(f"- {skill.strip()}")

        # Suggestions
        st.markdown("### 💡 Improvement Suggestions")
        st.write(result["suggestions"])

        # Interview Questions
        st.markdown("### 🎤 Interview Questions")
        st.write(result["interview_questions"])

        # -------------------------------
        # 📄 DOWNLOAD PDF
        # -------------------------------
        pdf_path = generate_pdf(result)

        with open(pdf_path, "rb") as f:
            st.download_button(
                "📄 Download Report",
                f,
                file_name="AI_Career_Report.pdf"
            )

    else:
        st.warning("⚠️ Please upload resume and enter job description")


# -------------------------------
# 💬 CHAT INTERFACE
# -------------------------------
st.markdown("---")
st.subheader("💬 Ask Career Questions")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
user_input = st.chat_input("Ask something about your career...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    # AI response (reuse agent)
    with st.chat_message("assistant"):
        response = analyze_resume(user_input, user_input)
        reply = str(response)

        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})