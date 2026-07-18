"""
Confidence tracker — logs wins, tracks a level + streak,
and uses one Groq call to turn recent wins into a specific,
non-generic encouraging note (not empty praise).
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.append(str(Path(__file__).parent.parent))

from data.local_store import get_growth, add_win, bump_streak
from lib.groq_client import call_groq

st.set_page_config(page_title="Confidence Reflection", page_icon="📈")
st.title("📈 Confidence Reflection")
st.caption("Small, specific wins add up — this tracks them so you don't have to rely on memory to see your own progress.")

growth = get_growth()

# Level + streak display

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Level", growth.get("level", 1))
with col2:
    st.metric("Streak", f"{growth.get('streak_days', 0)} days")
with col3:
    st.metric("Total Wins Logged", len(growth.get("wins", [])))

# Simple visual progress toward next level (every 3 wins = 1 level)
wins_count = len(growth.get("wins", []))
progress_in_level = wins_count % 3
st.progress(progress_in_level / 3, text=f"{progress_in_level}/3 wins toward Level {growth.get('level', 1) + 1}")

st.divider()

# Log a new win

st.subheader("Log a win")
with st.form("log_win_form"):
    win_text = st.text_input(
        "What did you get done? (Big or small — both count.)",
        placeholder="e.g. Asked a question in class today",
    )
    submitted = st.form_submit_button("✅ Log it", type="primary")

if submitted:
    if not win_text.strip():
        st.warning("Enter something before logging it.")
    else:
        updated_growth = add_win(win_text.strip())
        bump_streak()
        st.session_state["new_win_logged"] = True
        st.rerun()

st.divider()

# AI-generated encouragement based on recent wins 

st.subheader("Your progress, reflected back")

if st.button("✨ Generate encouragement from recent wins"):
    recent_wins = [w["text"] for w in growth.get("wins", [])[:5]]

    if not recent_wins:
        st.info("Log a few wins first, then generate this.")
    else:
        prompt = f"""A student has logged these recent accomplishments, most recent first:
{chr(10).join(f"- {w}" for w in recent_wins)}

Write ONE short, specific, genuinely encouraging sentence (max 2 sentences) that references at least one concrete detail from the list above. Avoid generic praise like "great job" or "keep it up" — be specific about what this pattern of wins actually shows about them. Do not use exclamation-point-heavy hype language."""

        with st.spinner("Reflecting on your recent progress..."):
            try:
                note = call_groq(prompt)
                st.success(note.strip())
            except Exception as e:
                st.error(f"Something went wrong calling Groq: {e}")

st.divider()

# Win history

st.subheader("Win history")
wins = growth.get("wins", [])
if not wins:
    st.info("No wins logged yet — add your first one above.")
else:
    for w in wins:
        st.markdown(f"**{w['date']}** — {w['text']}")