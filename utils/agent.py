from langchain_groq import ChatGroq
from utils.embeddings import create_vector_store
import streamlit as st

# 🔐 Load API key from Streamlit secrets
llm = ChatGroq(
    temperature=0,
    model_name="llama-3.1-8b-instant",
    api_key=st.secrets["GROQ_API_KEY"]
)

# =========================================================
# 🎯 RESUME ANALYSIS (RAG + MULTI-AGENT)
# =========================================================
def analyze_resume(resume_text, job_description):

    vectorstore = create_vector_store(resume_text)
    docs = vectorstore.similarity_search(job_description, k=3)
    context = "\n".join([doc.page_content for doc in docs])

    # 🤖 Score Agent
    score_prompt = f"""
    Give a score out of 100.

    Return ONLY number.

    CONTEXT:
    {context}

    JOB DESCRIPTION:
    {job_description}
    """
    score = llm.invoke(score_prompt).content.strip()

    # 🤖 Missing Skills Agent
    skills_prompt = f"""
    Identify missing skills.

    Return ONLY comma-separated values.
    No explanation.

    CONTEXT:
    {context}

    JOB DESCRIPTION:
    {job_description}
    """
    skills = llm.invoke(skills_prompt).content.strip()

    # 🤖 Suggestions Agent
    suggestion_prompt = f"""
    Give 5 short improvement suggestions.

    Each should be one line.
    No heading.

    CONTEXT:
    {context}

    JOB DESCRIPTION:
    {job_description}
    """
    suggestions = llm.invoke(suggestion_prompt).content.strip()

    # 🤖 Interview Questions Agent
    question_prompt = f"""
    Generate 3 interview questions.

    Keep them short.

    CONTEXT:
    {context}

    JOB DESCRIPTION:
    {job_description}
    """
    questions = llm.invoke(question_prompt).content.strip()

    return {
        "score": score,
        "missing_skills": skills,
        "suggestions": suggestions,
        "interview_questions": questions
    }


# =========================================================
# 💬 CHAT AGENT (FIXED)
# =========================================================
def chat_with_ai(user_input, resume_text=None):

    prompt = f"""
    You are an expert AI Career Coach.

    STRICT RULES:
    - Do NOT return JSON
    - Do NOT give resume score
    - Do NOT list hundreds of skills
    - Answer ONLY based on the user's question
    - Keep response short (max 5 bullet points)
    - Be practical and actionable

    If the question is vague (like "any suggestions"):
    → Give general career improvement advice

    RESUME CONTEXT:
    {resume_text if resume_text else "Not provided"}

    USER QUESTION:
    {user_input}

    OUTPUT FORMAT:
    - Bullet points only
    - Max 5 points
    """

    response = llm.invoke(prompt)
    return response.content