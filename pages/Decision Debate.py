"""
Decision-Debate — student enters a decision + two options.
Two separate Groq calls argue FOR and AGAINST, shown side by side.
The AI never picks a winner — it structures both sides so the student decides.
"""

import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).parent.parent))

from data.local_store import get_decisions, add_decision, update_decision_result
from lib.groq_client import call_groq

st.set_page_config(page_title="Decide", page_icon="⚖️")
st.title("⚖️ Decision Debate")
st.caption("Two AI viewpoints argue opposite sides of your decision — you make the call.")

# New decision form

with st.form("new_decision_form"):
    question = st.text_input("What are you deciding?", placeholder="e.g. Should I accept the internship offer from ABC Company?")
    col1, col2 = st.columns(2)
    with col1:
        option_a = st.text_input("Option A", placeholder="e.g. Accept the internship")
    with col2:
        option_b = st.text_input("Option B", placeholder="e.g. Keep applying to other companies")

    submitted = st.form_submit_button("⚖️ Run the debate", type="primary")

if submitted:
    if not question or not option_a or not option_b:
        st.warning("Fill in the question and both options before running the debate.")
    else:
        decision = add_decision(question, option_a, option_b)

        for_prompt = f"""You are an advisor arguing STRONGLY IN FAVOR of one option in a student's decision.

Decision: {question}
Option to argue FOR: {option_a}
(The alternative being considered is: {option_b})

Give a tight, honest case for choosing "{option_a}". 3-4 sentences. Be specific and realistic, not generic. Don't mention you're an AI or that this is one side of a debate — just make the case."""

        against_prompt = f"""You are an advisor arguing STRONGLY IN FAVOR of the alternative option in a student's decision.

Decision: {question}
Option to argue FOR: {option_b}
(The alternative being considered is: {option_a})

Give a tight, honest case for choosing "{option_b}" instead of "{option_a}". 3-4 sentences. Be specific and realistic, not generic. Don't mention you're an AI or that this is one side of a debate — just make the case."""

        with st.spinner("Building the case for both sides..."):
            try:
                case_for_a = call_groq(for_prompt)
                case_for_b = call_groq(against_prompt)
                update_decision_result(decision["id"], case_for_a, case_for_b)
                st.session_state["last_decision_id"] = decision["id"]
            except Exception as e:
                st.error(f"Something went wrong calling Groq: {e}")

st.divider()

# Display debate results

decisions = get_decisions()
# Show most recent first
decisions = sorted(decisions, key=lambda d: d["id"], reverse=True)

if not decisions:
    st.info("No decisions logged yet. Enter one above to run your first debate.")

for decision in decisions:
    if decision.get("for_a") is None and decision.get("for_b") is None:
        continue  # skip decisions that haven't been debated yet

    with st.container(border=True):
        st.markdown(f"### {decision['question']}")

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown(f"**✅ Case for: {decision['option_a']}**")
            st.write(decision["for_a"])
        with col_b:
            st.markdown(f"**✅ Case for: {decision['option_b']}**")
            st.write(decision["for_b"])

        with st.expander("Now decide"):
            choice = st.radio(
                "Which way are you leaning after reading both sides?",
                [decision["option_a"], decision["option_b"], "Still undecided"],
                key=f"choice_{decision['id']}",
            )
            if choice != "Still undecided":
                st.success(f"Logged: leaning toward **{choice}**. Trust it — you've seen both sides now.")