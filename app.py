import streamlit as st
from utils.parser import extract_text_from_pdf
from utils.agent import analyze_resume, chat_with_ai


# PDF
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title="AI Career Copilot", page_icon="🤖")

st.title("🤖 AI Career Copilot")# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# -------------------------------
# 📄 PDF FUNCTION
# -------------------------------
def generate_pdf(result):
    file_path = "report.pdf"
    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()

    content = []
    content.append(Paragraph(f"Score: {result['score']}", styles["Normal"]))
    content.append(Paragraph(f"Skills: {result['missing_skills']}", styles["Normal"]))
    content.append(Paragraph(f"Suggestions: {result['suggestions']}", styles["Normal"]))
    content.append(Paragraph(f"Questions: {result['interview_questions']}", styles["Normal"]))

    doc.build(content)
    return file_path

# -------------------------------
# INPUT
# -------------------------------
uploaded_file = st.file_uploader("📄 Upload Resume (PDF)", type="pdf")
job_desc = st.text_area("📝 Paste Job Description")

# -------------------------------
# ANALYZE
# -------------------------------
if st.button("🔍 Analyze"):

    if uploaded_file and job_desc:
        with st.spinner("Analyzing..."):

            resume_text = extract_text_from_pdf(uploaded_file)

            # Save for chat
            st.session_state["resume_text"] = resume_text

            result = analyze_resume(resume_text, job_desc)

        st.success("✅ Analysis Complete!")

        # Display
        st.subheader("📊 Resume Analysis")

        st.metric("Resume Score", result["score"])

        st.markdown("### ❌ Missing Skills")
        for s in result["missing_skills"].split(","):
            st.write(f"- {s.strip()}")

        st.markdown("### 💡 Suggestions")
        for s in result["suggestions"].split("\n"):
            if s.strip():
                st.write(f"- {s.strip()}")

        st.markdown("### 🎤 Interview Questions")
        for q in result["interview_questions"].split("\n"):
            if q.strip():
                st.write(f"- {q.strip()}")

        # PDF
        pdf = generate_pdf(result)
        with open(pdf, "rb") as f:
            st.download_button("📄 Download Report", f, "report.pdf")

    else:
        st.warning("Upload resume + job description")

# -------------------------------
# 💬 CHAT
# -------------------------------
st.markdown("---")
st.subheader("💬 Career Chat")

if "resume_text" not in st.session_state:
    st.info("Upload resume to get personalized answers")

# Show history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input
user_input = st.chat_input("Ask career questions...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        # ✅ THIS IS THE FIX
        reply = chat_with_ai(
            user_input,
            st.session_state.get("resume_text")
        )
        clean_lines = reply.split("\n")

        for line in clean_lines:
            if line.strip() and len(line) < 200:
                st.write(f"- {line.strip()}")

    st.session_state.messages.append({"role": "assistant", "content": reply})