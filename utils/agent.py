from langchain_groq import ChatGroq
from utils.embeddings import create_vector_store
from dotenv import load_dotenv
import os

# 🔐 Load environment variables
load_dotenv()

import streamlit as st

llm = ChatGroq(
    temperature=0,
    model_name="llama-3.1-8b-instant",
    api_key=st.secrets["GROQ_API_KEY"]
)

# =========================================================
# 🎯 MAIN FUNCTION → RESUME ANALYSIS (RAG + MULTI-AGENT)
# =========================================================
def analyze_resume(resume_text, job_description):

    # 🔥 RAG: Create vector DB
    vectorstore = create_vector_store(resume_text)
    docs = vectorstore.similarity_search(job_description, k=3)
    context = "\n".join([doc.page_content for doc in docs])

    # -------------------------------
    # 🤖 Agent 1: Resume Score
    # -------------------------------
    score_prompt = f"""
    Based on the resume context and job description, give a score out of 100.

    Return ONLY a number.

    CONTEXT:
    {context}

    JOB DESCRIPTION:
    {job_description}
    """

    score = llm.invoke(score_prompt).content.strip()

    # -------------------------------
    # 🤖 Agent 2: Missing Skills
    # -------------------------------
    skills_prompt = f"""
    Identify missing skills.

    Return ONLY a clean comma-separated list.
    No explanation, no sentences.

    CONTEXT:
    {context}

    JOB DESCRIPTION:
    {job_description}
    """

    skills = llm.invoke(skills_prompt).content.strip()

    # -------------------------------
    # 🤖 Agent 3: Suggestions
    # -------------------------------
    suggestion_prompt = f"""
    Give 5 short improvement suggestions.

    Each suggestion must be:
    - One line
    - Clear and actionable
    - No paragraphs

    CONTEXT:
    {context}

    JOB DESCRIPTION:
    {job_description}
    """

    suggestions = llm.invoke(suggestion_prompt).content.strip()

    # -------------------------------
    # 🤖 Agent 4: Interview Questions
    # -------------------------------
    question_prompt = f"""
    Generate 3 interview questions.

    Keep them concise and relevant.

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
# 💬 CHAT AGENT (SEPARATE FROM ANALYSIS)
# =========================================================
def chat_with_ai(user_input, resume_text=None):

    if resume_text:
        prompt = f"""
        You are an AI Career Coach.

        Use the resume context if helpful.

        RESUME:
        {resume_text}

        QUESTION:
        {user_input}
        """
    else:
        prompt = f"""
        You are an AI Career Coach.

        Answer clearly and professionally.

        QUESTION:
        {user_input}
        """

    response = llm.invoke(prompt)
    return response.content