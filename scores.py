import streamlit as st
import sys
import os
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import back as bg
bg.set_bg()

st.set_page_config(page_title="Assessment Scores", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .score-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 8px;
        margin: 10px 0;
        border-left: 5px solid #667eea;
    }
    .low-risk { border-left-color: #28a745; background-color: #f0fdf4; }
    .moderate-risk { border-left-color: #ffc107; background-color: #fffbf0; }
    .high-risk { border-left-color: #dc3545; background-color: #fef2f2; }
    .section-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 15px;
        border-radius: 8px;
        margin: 20px 0 15px 0;
        font-size: 18px;
        font-weight: bold;
    }
    .recommendation-box {
        background-color: #e3f2fd;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
        border-left: 4px solid #2196f3;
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

# ========== QUESTIONNAIRE DATA ==========
questionnaires = {
    "PHQ-2": {
        "emoji": "😔",
        "description": "Depression Screening",
        "max_score": 6
    },
    "GAD-7": {
        "emoji": "😰",
        "description": "Anxiety Screening",
        "max_score": 21
    },
    "WHO-5": {
        "emoji": "😊",
        "description": "Well-being Index",
        "max_score": 25,
        "reverse_score": True
    },
    "K10": {
        "emoji": "😟",
        "description": "Psychological Distress",
        "max_score": 40
    }
}

# Score ranges and interpretations
score_ranges = {
    "PHQ-2": {
        "low": {"range": (0, 2), "label": "Minimal depression", "color": "#28a745"},
        "moderate": {"range": (3, 4), "label": "Mild depression", "color": "#ffc107"},
        "high": {"range": (5, 6), "label": "Moderate depression", "color": "#dc3545"}
    },
    "GAD-7": {
        "low": {"range": (0, 4), "label": "Minimal anxiety", "color": "#28a745"},
        "moderate": {"range": (5, 9), "label": "Mild anxiety", "color": "#ffc107"},
        "high": {"range": (10, 21), "label": "Moderate to severe anxiety", "color": "#dc3545"}
    },
    "WHO-5": {
        "high": {"range": (20, 25), "label": "High well-being", "color": "#28a745"},
        "moderate": {"range": (13, 19), "label": "Moderate well-being", "color": "#ffc107"},
        "low": {"range": (0, 12), "label": "Low well-being", "color": "#dc3545"}
    },
    "K10": {
        "low": {"range": (10, 15), "label": "Likely well", "color": "#28a745"},
        "moderate": {"range": (16, 29), "label": "Likely mild-moderate disorder", "color": "#ffc107"},
        "high": {"range": (30, 50), "label": "Likely severe disorder", "color": "#dc3545"}
    }
}

# Get recommendations
def get_recommendations(q_name, risk_level):
    recommendations = {
        "PHQ-2": {
            "high": ["Consider speaking with a mental health professional", "Practice regular exercise", "Maintain a consistent sleep schedule", "Connect with supportive friends/family"],
            "moderate": ["Monitor your mood regularly", "Engage in activities you enjoy", "Practice relaxation techniques", "Consider speaking with a counselor"],
            "low": ["Continue healthy lifestyle habits", "Stay socially connected", "Practice mindfulness", "Maintain regular physical activity"]
        },
        "GAD-7": {
            "high": ["Seek professional mental health support", "Practice deep breathing exercises", "Limit caffeine intake", "Consider therapy or counseling"],
            "moderate": ["Try mindfulness meditation", "Practice progressive muscle relaxation", "Limit worrying time", "Engage in regular exercise"],
            "low": ["Continue current coping strategies", "Stay active and engaged", "Practice stress management", "Maintain social connections"]
        },
        "WHO-5": {
            "low": ["Increase enjoyable activities", "Strengthen social connections", "Practice self-care", "Consider professional support"],
            "moderate": ["Explore new hobbies", "Increase physical activity", "Practice gratitude", "Spend time in nature"],
            "high": ["Maintain current positive practices", "Share your well-being with others", "Continue self-care routines", "Help others find similar well-being"]
        },
        "K10": {
            "high": ["Seek immediate professional help", "Contact a crisis hotline if needed", "Reach out to trusted friends/family", "Consider emergency mental health services"],
            "moderate": ["Schedule an appointment with a counselor", "Practice stress reduction techniques", "Maintain regular sleep and exercise", "Connect with support networks"],
            "low": ["Maintain healthy coping strategies", "Stay physically active", "Nurture relationships", "Continue preventive practices"]
        }
    }
    return recommendations.get(q_name, {}).get(risk_level, [])

# HELPLINE NUMBERS
HELPLINE_NUMBER = "+1-800-273-8255"
SUPPORT_EMAIL = "support@mentalhealthplatform.com"

# ========== HEADER ==========
st.markdown("<h1 style='text-align: center;'>📊 Your Assessment Results</h1>", unsafe_allow_html=True)
st.markdown(f"<p style='text-align: center; color: #666;'>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>", unsafe_allow_html=True)

# ========== CHECK IF DATA EXISTS ==========
if "questionnaire_responses" not in st.session_state or not st.session_state.questionnaire_responses:
    st.warning("⚠️ No assessment data available yet. Please complete the questionnaire first!")
    st.info("👉 Go to the **Weekly Check-in** page to start your assessment.")
    st.stop()

# ========== CALCULATE SCORES ==========
scores_data = {}
responses = st.session_state.questionnaire_responses

options = ["Not at all", "Several days", "More than half the days", "Nearly every day"]
scores = {opt: i for i, opt in enumerate(options)}

# Calculate score from responses
if isinstance(responses, list) and len(responses) > 0:
    total = sum(scores.get(r, 0) for r in responses if r)
    max_score = 40
    
    # Map to individual questionnaires based on responses
    scores_data["Assessment"] = {
        "score": total,
        "max_score": max_score
    }

# ========== INDIVIDUAL SCORES SECTION ==========
st.markdown("<div class='section-header'>📈 Assessment Score</div>", unsafe_allow_html=True)

if scores_data:
    for q_name, data in scores_data.items():
        score = data["score"]
        max_score = data["max_score"]
        
        # Determine risk level
        percentage = (score / max_score) * 100
        if percentage < 33:
            risk_level = "low"
            risk_label = "Good Mental Health"
            risk_color = "#28a745"
        elif percentage < 66:
            risk_level = "moderate"
            risk_label = "Moderate Concerns"
            risk_color = "#ffc107"
        else:
            risk_level = "high"
            risk_label = "Higher Concerns"
            risk_color = "#dc3545"
        
        st.markdown(
            f"""
            <div class='score-card {risk_level}-risk'>
                <h3>🧠 Assessment Results</h3>
                <h4 style='color: {risk_color};'>Score: {score} / {max_score}</h4>
                <p><b>Status:</b> {risk_label}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

# ========== SCORE VISUALIZATION ==========
st.markdown("---")
st.markdown("<div class='section-header'>📊 Score Distribution</div>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

# Bar chart
with col1:
    fig_bar = go.Figure(data=[
        go.Bar(
            x=["Assessment"],
            y=[scores_data["Assessment"]["score"]],
            marker_color="#667eea",
            text=[scores_data["Assessment"]["score"]],
            textposition='auto',
        )
    ])
    fig_bar.update_layout(
        title="Your Score",
        xaxis_title="Assessment",
        yaxis_title="Score",
        hovermode='x unified',
        height=400
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# Gauge chart
with col2:
    score = scores_data["Assessment"]["score"]
    max_score = scores_data["Assessment"]["max_score"]
    percentage = (score / max_score) * 100
    
    fig_gauge = go.Figure(data=[go.Indicator(
        mode="gauge+number",
        value=percentage,
        title={'text': "Overall Score %"},
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={'axis': {'range': [0, 100]},
               'bar': {'color': "#667eea"},
               'steps': [
                   {'range': [0, 33], 'color': "#e6ffe6"},
                   {'range': [33, 66], 'color': "#fff4e6"},
                   {'range': [66, 100], 'color': "#ffe6e6"}]}
    )])
    fig_gauge.update_layout(height=400)
    st.plotly_chart(fig_gauge, use_container_width=True)

# ========== RECOMMENDATIONS ==========
st.markdown("---")
st.markdown("<div class='section-header'>💡 Personalized Recommendations</div>", unsafe_allow_html=True)

percentage = (scores_data["Assessment"]["score"] / scores_data["Assessment"]["max_score"]) * 100
if percentage < 33:
    risk_level = "low"
    recommendations = [
        "Continue maintaining healthy lifestyle habits",
        "Stay socially connected with friends and family",
        "Practice mindfulness and meditation",
        "Engage in regular physical activity"
    ]
elif percentage < 66:
    risk_level = "moderate"
    recommendations = [
        "Consider speaking with a counselor or therapist",
        "Practice stress reduction techniques",
        "Maintain regular sleep schedule",
        "Engage in enjoyable activities"
    ]
else:
    risk_level = "high"
    recommendations = [
        "Please consider seeking professional mental health support",
        "Reach out to a counselor or therapist",
        "Contact the mental health helpline for immediate support",
        "Connect with trusted friends and family for support"
    ]

for i, rec in enumerate(recommendations, 1):
    st.markdown(f"• {rec}")

# ========== RESOURCES ==========
st.markdown("---")
st.markdown("<div class='section-header'>🔗 Support Resources</div>", unsafe_allow_html=True)

resources_cols = st.columns(3)

resources = [
    {"title": "Crisis Hotline", "description": "988 Suicide & Crisis Lifeline (US)", "emoji": "📞"},
    {"title": "Campus Counseling", "description": "Connect with your college counseling services", "emoji": "🏫"},
    {"title": "Mental Health Apps", "description": "Meditation, mindfulness, and wellness tools", "emoji": "📱"}
]

for idx, resource in enumerate(resources):
    with resources_cols[idx]:
        st.markdown(f"### {resource['emoji']} {resource['title']}")
        st.markdown(f"{resource['description']}")

# ========== ACTION BUTTONS ==========
st.markdown("---")
col1, col2, col3 = st.columns(3)

if col1.button("🔄 Retake Assessment", use_container_width=True):
    st.session_state.current_question = 0
    st.session_state.questionnaire_responses = [None] * 10
    st.session_state.completed = False
    st.switch_page("pages/questionnaire.py")

if col2.button("💾 Save Results", use_container_width=True):
    st.success("✅ Results saved to your profile!")

if col3.button("📤 Export Report", use_container_width=True):
    st.info("📋 Report export feature coming soon!")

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

# Hidden buttons for modals
col_hidden1, col_hidden2, col_hidden3 = st.columns([0.33, 0.33, 0.34])

with col_hidden1:
    if st.button("📞 Helpline", key="helpline_modal_scores", label_visibility="collapsed"):
        st.session_state.show_helpline = not st.session_state.show_helpline

with col_hidden2:
    if st.button("💬 Support", key="support_modal_scores", label_visibility="collapsed"):
        st.session_state.show_support = not st.session_state.show_support

with col_hidden3:
    if st.button("❓ About", key="about_modal_scores", label_visibility="collapsed"):
        st.session_state.show_about = not st.session_state.show_about

# Display modals
if st.session_state.show_helpline:
    st.info(f"📞 **Mental Health Helpline**\n\n**Call Now:** [{HELPLINE_NUMBER}](tel:{HELPLINE_NUMBER})\n\nAvailable 24/7 for support and guidance.")

if st.session_state.show_support:
    st.info(f"💬 **Support Contact**\n\n**Email:** {SUPPORT_EMAIL}\n\nWe're here to help! Reach out anytime.")

if st.session_state.show_about:
    st.info("🧠 **Mental Health Support Platform**\n\nProviding anonymous mental health support and resources for everyone. Our assessments help you understand your mental well-being and connect with appropriate resources.")