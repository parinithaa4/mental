import streamlit as st
import sys
import os
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import background as bg
bg.set_bg()

st.set_page_config(page_title="Weekly Check-in", layout="centered")

# Custom CSS for better styling
st.markdown("""
<style>
    .question-text {
        font-size: 22px;
        font-weight: 600;
        color: #333;
        margin: 40px 0 30px 0;
        line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)

# ========== SESSION STATE ==========
if "show_helpline" not in st.session_state:
    st.session_state.show_helpline = False

if "show_support" not in st.session_state:
    st.session_state.show_support = False

if "show_about" not in st.session_state:
    st.session_state.show_about = False

if "current_question" not in st.session_state:
    st.session_state.current_question = 0

if "questionnaire_responses" not in st.session_state:
    st.session_state.questionnaire_responses = [None] * 10

if "completed" not in st.session_state:
    st.session_state.completed = False

# ========== QUESTIONNAIRE DATA ==========
questionnaires = {
    "Assessment": {
        "questions": [
            "Little interest or pleasure in doing things",
            "Feeling down, depressed, or hopeless",
            "Feeling nervous, anxious, or on edge",
            "Not being able to stop worrying",
            "I have felt cheerful and in good spirits",
            "I have felt calm and relaxed",
            "Tired for no good reason",
            "Nervous",
            "Depressed",
            "Everything was an effort"
        ],
        "options": ["Not at all", "Several days", "More than half the days", "Nearly every day"],
        "max_score": 40
    }
}

# HELPLINE NUMBERS
HELPLINE_NUMBER = "+1-800-273-8255"
SUPPORT_EMAIL = "support@mentalhealthplatform.com"

# ========== HEADER ==========
st.markdown("<h1 style='text-align: center;'>🧠 Mental Health Check-in</h1>", unsafe_allow_html=True)

# ========== PROGRESS BAR ==========
progress = (st.session_state.current_question + 1) / 10
st.progress(progress)

# ========== QUESTION DISPLAY ==========
questions = questionnaires["Assessment"]["questions"]
current_question_idx = st.session_state.current_question
question_text = questions[current_question_idx]

st.markdown(f"<div class='question-text'>{question_text}</div>", unsafe_allow_html=True)

# Get previously selected answer if exists
previous_answer = st.session_state.questionnaire_responses[current_question_idx]

# Radio selection
answer = st.radio(
    label="Your response:",
    options=questionnaires["Assessment"]["options"],
    index=questionnaires["Assessment"]["options"].index(previous_answer) if previous_answer else None,
    key=f"q_{current_question_idx}_{st.session_state.current_question}",
    label_visibility="collapsed"
)

# ========== STORE ANSWER ==========
st.session_state.questionnaire_responses[current_question_idx] = answer

# ========== NAVIGATION BUTTONS ==========
st.markdown("---")
col1, col2, col3 = st.columns([1, 1, 1])

# Previous button
if col1.button("⬅ Previous", use_container_width=True):
    if st.session_state.current_question > 0:
        st.session_state.current_question -= 1
        st.rerun()

# Middle column (empty)
col2.markdown(f"<div style='text-align: center; padding: 10px;'></div>", unsafe_allow_html=True)

# Next button
if col3.button("Next ➡", use_container_width=True):
    if answer is not None:
        if st.session_state.current_question < 9:
            st.session_state.current_question += 1
        else:
            st.session_state.completed = True
        st.rerun()
    else:
        st.error("⚠️ Please select an answer before proceeding!")

# ========== COMPLETION MESSAGE ==========
if st.session_state.completed:
    st.markdown("---")
    st.success("✅ All assessments completed!")
    st.info("👉 View your results below or click the button to go to detailed scores page.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 View Detailed Results", use_container_width=True):
            st.switch_page("pages/scores.py")
    
    with col2:
        if st.button("🔄 Start Over", use_container_width=True):
            st.session_state.current_question = 0
            st.session_state.questionnaire_responses = [None] * 10
            st.session_state.completed = False
            st.rerun()

# ========== FOOTER ICONS (Fixed Bottom Right) ==========
st.markdown("""
<div style='position: fixed; bottom: 20px; right: 20px; display: flex; flex-direction: column; gap: 10px; z-index: 999;'>
    <div style='width: 50px; height: 50px; background-color: #667eea; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 24px; cursor: pointer; box-shadow: 0px 4px 10px rgba(0,0,0,0.2); transition: all 0.3s;' 
         onmouseover="this.style.transform='scale(1.1)'; this.style.boxShadow='0px 6px 15px rgba(0,0,0,0.3)';" 
         onmouseout="this.style.transform='scale(1)'; this.style.boxShadow='0px 4px 10px rgba(0,0,0,0.2)';">
        📞
    </div>
    <div style='width: 50px; height: 50px; background-color: #764ba2; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 24px; cursor: pointer; box-shadow: 0px 4px 10px rgba(0,0,0,0.2); transition: all 0.3s;' 
         onmouseover="this.style.transform='scale(1.1)'; this.style.boxShadow='0px 6px 15px rgba(0,0,0,0.3)';" 
         onmouseout="this.style.transform='scale(1)'; this.style.boxShadow='0px 4px 10px rgba(0,0,0,0.2)';">
        💬
    </div>
    <div style='width: 50px; height: 50px; background-color: #f093fb; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 24px; cursor: pointer; box-shadow: 0px 4px 10px rgba(0,0,0,0.2); transition: all 0.3s;' 
         onmouseover="this.style.transform='scale(1.1)'; this.style.boxShadow='0px 6px 15px rgba(0,0,0,0.3)';" 
         onmouseout="this.style.transform='scale(1)'; this.style.boxShadow='0px 4px 10px rgba(0,0,0,0.2)';">
        ❓
    </div>
</div>
""", unsafe_allow_html=True)

# Hidden buttons for modals (below main content)
col_hidden1, col_hidden2, col_hidden3 = st.columns([0.33, 0.33, 0.34])

with col_hidden1:
    if st.button("📞", key="helpline_modal_quest", label_visibility="collapsed"):
        st.session_state.show_helpline = not st.session_state.show_helpline

with col_hidden2:
    if st.button("💬", key="support_modal_quest", label_visibility="collapsed"):
        st.session_state.show_support = not st.session_state.show_support

with col_hidden3:
    if st.button("❓", key="about_modal_quest", label_visibility="collapsed"):
        st.session_state.show_about = not st.session_state.show_about

# Display modals
if st.session_state.show_helpline:
    st.info(f"📞 **Mental Health Helpline**\n\n**Call Now:** [{HELPLINE_NUMBER}](tel:{HELPLINE_NUMBER})\n\nAvailable 24/7 for support and guidance.")

if st.session_state.show_support:
    st.info(f"💬 **Support Contact**\n\n**Email:** {SUPPORT_EMAIL}\n\nWe're here to help! Reach out anytime.")

if st.session_state.show_about:
    st.info("🧠 **Mental Health Support Platform**\n\nProviding anonymous mental health support and resources for everyone. Complete our assessments to understand your mental well-being.")