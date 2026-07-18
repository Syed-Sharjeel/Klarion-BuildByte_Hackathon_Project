"""
Career Tracker - takes the student's profile (from local_store) and returns
ranked career paths with compatibility scores.

"""

import json
import sys
from pathlib import Path
from lib.groq_client import call_groq
import streamlit as st

# Allow imports from project root when Streamlit runs this page directly
sys.path.append(str(Path(__file__).parent.parent))

from data.local_store import get_profile, update_profile

st.set_page_config(page_title="Career Tracker", page_icon="🧭")
st.title("Career Tracker")
st.caption("Maps your projects, skills, and interests to real career paths — with a compatibility score and gap analysis for each.")

profile = get_profile()
if not profile:
    st.warning("Your profile is empty. Please fill it out in the app's main page before using the Career Tracker.")
    st.stop()
with st.expander("Your profile", expanded=False):
    name = st.text_input("Name", value=profile.get("name", ""))
    major = st.text_input("Major", value=profile.get("major", ""))
    year = st.text_input("Year", value=profile.get("year", ""))
    skills = st.text_area("Skills (comma-separated)", value=", ".join(profile.get("skills", [])))
    interests = st.text_area("Interests (comma-separated)", value=", ".join(profile.get("interests", [])))
    projects = st.text_area("Projects (one per line)", value="\n".join(profile.get("projects", [])))

    if st.button("Save profile changes"):
        updated = update_profile({
            "name": name,
            "major": major,
            "year": year,
            "skills": [s.strip() for s in skills.split(",") if s.strip()],
            "interests": [i.strip() for i in interests.split(",") if i.strip()],
            "projects": [p.strip() for p in projects.split("\n") if p.strip()],
        })
        profile = updated
        st.success("Profile updated.")

st.divider()

# Display current profile

col1, col2 = st.columns(2)
with col1:
    st.markdown(f"**Name:** {profile.get('name')}")
    st.markdown(f"**Major:** {profile.get('major')}  •  **Year:** {profile.get('year')}")
    st.markdown("**Skills:**")
    st.write(", ".join(profile.get("skills", [])))
with col2:
    st.markdown("**Interests:**")
    st.write(", ".join(profile.get("interests", [])))
    st.markdown("**Projects:**")
    for p in profile.get("projects", []):
        st.write(f"- {p}")

st.divider()

# Generate career paths

if st.button("Generate Career Paths", type="primary"):
    prompt = f"""You are a career guidance expert for engineering and tech students.

Given this student profile:
- Name: {profile.get('name')}
- Major: {profile.get('major')}, {profile.get('year')}
- Skills: {', '.join(profile.get('skills', []))}
- Interests: {', '.join(profile.get('interests', []))}
- Projects: {'; '.join(profile.get('projects', []))}

Suggest the top 5 career paths that genuinely fit this profile. For each path, respond ONLY with valid JSON in this exact structure, no preamble, no markdown fences:

{{
  "careers": [
    {{
      "title": "Career path name",
      "compatibility_score": 87,
      "why_it_fits": "1-2 sentence explanation referencing specific skills/projects above",
      "skill_gaps": ["gap 1", "gap 2"],
      "next_step": "One concrete, specific action to move toward this path"
    }}
  ]
}}

Order careers by compatibility_score, highest first. Be specific and honest — don't inflate scores."""

    with st.spinner("Analyzing your profile against real career paths..."):
        try:
            response_text = call_groq(prompt)
            # Strip accidental markdown fences if the model adds them anyway
            cleaned = response_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            result = json.loads(cleaned)
            st.session_state["career_results"] = result["careers"]
        except json.JSONDecodeError:
            st.error("Couldn't parse the response as JSON. Raw output below:")
            st.code(response_text)
        except Exception as e:
            st.error(f"Something went wrong calling Groq: {e}")

# Display results

if "career_results" in st.session_state:
    st.subheader("Your Top Career Matches")
    for i, career in enumerate(st.session_state["career_results"], start=1):
        with st.container(border=True):
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.markdown(f"### {i}. {career.get('title')}")
            with col_b:
                st.metric("Compatibility", f"{career.get('compatibility_score')}%")

            st.write(career.get("why_it_fits", ""))

            gaps = career.get("skill_gaps", [])
            if gaps:
                st.markdown("**Skill gaps to close:**")
                st.write(", ".join(gaps))

            st.markdown(f"**Next step:** {career.get('next_step', '')}")