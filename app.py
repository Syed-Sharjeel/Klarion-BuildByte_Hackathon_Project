import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).parent))

from data.local_store import is_profile_complete, create_profile
from data.local_store import reset_store
if not is_profile_complete():
    st.title("Welcome — let's set up your profile")
    with st.form("onboarding"):
        name = st.text_input("Name")
        major = st.text_input("Major")
        year = st.text_input("Year")
        skills = st.text_area("Skills (comma-separated)")
        interests = st.text_area("Interests (comma-separated)")
        if st.form_submit_button("Get started"):
            create_profile(
                name, major, year,
                [s.strip() for s in skills.split(",") if s.strip()],
                [i.strip() for i in interests.split(",") if i.strip()],
            )
            st.rerun()
    st.stop()

from data.local_store import get_profile, get_growth, get_decisions

st.set_page_config(page_title="Klarion", page_icon="🎓", layout="wide")

profile = get_profile()
growth = get_growth()
decisions = get_decisions()

st.title("🎓 Klarion")
st.caption("AI that builds your decision-making muscle — not one that replaces it.")

st.markdown(f"### Welcome back, {profile.get('name', 'there')} 👋")

st.divider()

# Snapshot cards

col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):
        st.markdown("#### 🧭 Career Tracker")
        st.write(f"**{profile.get('major', '')}**, {profile.get('year', '')}")
        st.write(f"{len(profile.get('projects', []))} projects on record")
        st.page_link("pages/Career Tracker.py", label="Open Career GPS →")

with col2:
    with st.container(border=True):
        st.markdown("#### ⚖️ Decision Debate")
        pending = [d for d in decisions if d.get("for_a") is None]
        debated = [d for d in decisions if d.get("for_a") is not None]
        st.write(f"{len(debated)} decisions debated")
        st.write(f"{len(pending)} pending")
        st.page_link("pages/Decision Debate.py", label="Open Decision Debate →")

with col3:
    with st.container(border=True):
        st.markdown("#### 📈 Confidence Tracker")
        st.write(f"Level {growth.get('level', 1)} • {growth.get('streak_days', 0)}-day streak")
        st.write(f"{len(growth.get('wins', []))} wins logged")
        st.page_link("pages/Confidence Reflection.py", label="Open Confidence Reflector →")

st.divider()

# Recent activity

st.subheader("Recent activity")

recent_wins = growth.get("wins", [])[:3]
recent_decisions = sorted(decisions, key=lambda d: d["id"], reverse=True)[:2]

if not recent_wins and not recent_decisions:
    st.info("Nothing logged yet — head into any tab on the left to get started.")
else:
    if recent_wins:
        st.markdown("**Latest wins:**")
        for w in recent_wins:
            st.write(f"- {w['date']} — {w['text']}")

    if recent_decisions:
        st.markdown("**Latest decisions:**")
        for d in recent_decisions:
            status = "debated" if d.get("for_a") else "pending"
            st.write(f"- {d['question']} _( {status} )_")
with st.sidebar:
    st.divider()
    if st.button("🔄 Reset demo data"):
        reset_store()
        st.rerun()
st.divider()
st.caption("Built for BuildByte Hackathon — Career Tracker, Decision Debate, and Confidence Tracker, all powered by Groq Llama.")