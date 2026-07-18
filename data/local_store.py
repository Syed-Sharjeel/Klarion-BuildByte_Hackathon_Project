"""
Simple JSON-file-based persistence.
Holds: student profile, decision history, confidence streak/wins.

Profile starts EMPTY. The app is expected to check `is_profile_complete()`
on load and show an onboarding form (like a one-time "create account" step)
before letting the user into Career / Decide / Growth.
"""

import json
import os
from datetime import datetime
from pathlib import Path

STORE_PATH = Path(__file__).parent / "store.json"

DEFAULT_STORE = {
    "profile": None,
    "decisions": [],
    "growth": {
        "level": 1,
        "streak_days": 0,
        "wins": [],
    },
}

REQUIRED_PROFILE_FIELDS = ["name", "major", "year", "skills", "interests"]


def _ensure_store_exists() -> None:
    """Create store.json with empty defaults if it doesn't exist yet."""
    if not STORE_PATH.exists():
        _write(DEFAULT_STORE)


def _read() -> dict:
    _ensure_store_exists()
    with open(STORE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _write(data: dict) -> None:
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# Profile / Onboarding

def get_profile() -> dict | None:
    """Returns the profile dict, or None if onboarding hasn't happened yet."""
    return _read().get("profile")


def is_profile_complete() -> bool:
    """Used by app.py to decide whether to show the onboarding form."""
    profile = get_profile()
    if not profile:
        return False
    return all(profile.get(field) for field in REQUIRED_PROFILE_FIELDS)


def create_profile(
    name: str,
    major: str,
    year: str,
    skills: list[str],
    interests: list[str],
    projects: list[str] | None = None,
) -> dict:
    """Called once from the onboarding form to create the profile."""
    data = _read()
    data["profile"] = {
        "name": name,
        "major": major,
        "year": year,
        "skills": skills,
        "interests": interests,
        "projects": projects or [],
    }
    _write(data)
    return data["profile"]


def update_profile(updates: dict) -> dict:
    """For editing an existing profile later (e.g. from within Career.py)."""
    data = _read()
    if data.get("profile") is None:
        data["profile"] = {}
    data["profile"].update(updates)
    _write(data)
    return data["profile"]


# Decisions

def get_decisions() -> list:
    return _read()["decisions"]


def add_decision(question: str, option_a: str, option_b: str) -> dict:
    data = _read()
    new_id = max([d["id"] for d in data["decisions"]], default=0) + 1
    decision = {
        "id": new_id,
        "question": question,
        "option_a": option_a,
        "option_b": option_b,
        "for_a": None,
        "for_b": None,
        "created_at": datetime.now().isoformat(),
    }
    data["decisions"].append(decision)
    _write(data)
    return decision


def update_decision_result(decision_id: int, for_a: str, for_b: str) -> None:
    """Save the AI-generated for/against arguments once the debate call completes."""
    data = _read()
    for d in data["decisions"]:
        if d["id"] == decision_id:
            d["for_a"] = for_a
            d["for_b"] = for_b
            break
    _write(data)


# Growth / Confidence

def get_growth() -> dict:
    return _read()["growth"]


def add_win(text: str) -> dict:
    data = _read()
    data["growth"]["wins"].insert(0, {"text": text, "date": datetime.now().strftime("%Y-%m-%d")})
    # simple leveling: every 3 wins bumps a level
    if len(data["growth"]["wins"]) % 3 == 0:
        data["growth"]["level"] += 1
    _write(data)
    return data["growth"]


def bump_streak() -> int:
    data = _read()
    data["growth"]["streak_days"] += 1
    _write(data)
    return data["growth"]["streak_days"]


# Reset

def reset_store() -> None:
    """Wipe everything, including the profile — forces onboarding again on next load."""
    if STORE_PATH.exists():
        os.remove(STORE_PATH)
    _write(DEFAULT_STORE)