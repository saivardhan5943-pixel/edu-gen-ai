"""
EduGenius AI - Authentication & Student Profile Service
Handles secure login, registration, session persistence, streaks, and gamification points.
"""

from datetime import datetime, date
import streamlit as st
from database.database import get_db, hash_password, verify_password
from database.models import User, Achievement, UserAchievement


class AuthService:
    """Manages user authentication and user session lifecycle."""

    @staticmethod
    def authenticate(username_or_email: str, password: str) -> User | None:
        """Authenticate user by username or email with verified PBKDF2 hash."""
        with get_db() as db:
            user = (
                db.query(User)
                .filter(
                    (User.username == username_or_email.strip()) |
                    (User.email == username_or_email.strip().lower())
                )
                .first()
            )
            if not user:
                return None

            if verify_password(password, user.password_hash, user.salt):
                # Update streak and last active
                AuthService._update_user_activity(db, user)
                # Detach or load attributes into dict
                user_dict = {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "full_name": user.full_name,
                    "role": user.role,
                    "learning_level": user.learning_level,
                    "preferred_language": user.preferred_language,
                    "total_points": user.total_points,
                    "current_streak": user.current_streak,
                    "highest_streak": user.highest_streak,
                    "bio": user.bio or ""
                }
                return user_dict
            return None

    @staticmethod
    def register(username: str, email: str, password: str, full_name: str, role: str = "student", learning_level: str = "Beginner") -> tuple[bool, str]:
        """Register a new student or educator with unique checks and password hashing."""
        username = username.strip()
        email = email.strip().lower()

        if len(username) < 3:
            return False, "Username must be at least 3 characters."
        if "@" not in email or "." not in email:
            return False, "Please enter a valid email address."
        if len(password) < 6:
            return False, "Password must be at least 6 characters long."

        with get_db() as db:
            if db.query(User).filter(User.username == username).first():
                return False, f"Username '{username}' is already taken."
            if db.query(User).filter(User.email == email).first():
                return False, f"Email '{email}' is already registered."

            pwd_hash, salt = hash_password(password)
            new_user = User(
                username=username,
                email=email,
                password_hash=pwd_hash,
                salt=salt,
                full_name=full_name.strip() or username.capitalize(),
                role=role,
                learning_level=learning_level,
                preferred_language="en",
                total_points=50, # Welcome bonus
                current_streak=1,
                highest_streak=1,
                bio="Eager student exploring AI-driven learning pathways."
            )
            db.add(new_user)
            db.flush()

            # Award Welcome Achievement
            first_badge = db.query(Achievement).filter(Achievement.code == "FIRST_LESSON").first()
            if first_badge:
                db.add(UserAchievement(user_id=new_user.id, achievement_id=first_badge.id))

            return True, "Registration successful! You can now log in."

    @staticmethod
    def _update_user_activity(db, user: User):
        """Update daily learning streak and last active date."""
        now = datetime.utcnow()
        if user.last_active_date:
            last_date = user.last_active_date.date()
            today = now.date()
            diff_days = (today - last_date).days

            if diff_days == 1:
                user.current_streak += 1
                if user.current_streak > user.highest_streak:
                    user.highest_streak = user.current_streak
            elif diff_days > 1:
                user.current_streak = 1
        else:
            user.current_streak = 1

        user.last_active_date = now

    @staticmethod
    def award_points(user_id: int, points: int, reason: str = "") -> int:
        """Award points to the student and update session state."""
        with get_db() as db:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user.total_points += points
                db.flush()
                new_total = user.total_points
                if "user" in st.session_state and st.session_state.user.get("id") == user_id:
                    st.session_state.user["total_points"] = new_total
                return new_total
        return 0

    @staticmethod
    def get_user_profile(user_id: int) -> dict | None:
        """Fetch fresh user profile from DB."""
        with get_db() as db:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return None
            return {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role,
                "learning_level": user.learning_level,
                "preferred_language": user.preferred_language,
                "total_points": user.total_points,
                "current_streak": user.current_streak,
                "highest_streak": user.highest_streak,
                "bio": user.bio or "",
                "created_at": user.created_at
            }

    @staticmethod
    def update_profile(user_id: int, full_name: str, bio: str, learning_level: str, preferred_language: str) -> bool:
        """Update student profile preferences."""
        with get_db() as db:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return False
            user.full_name = full_name
            user.bio = bio
            user.learning_level = learning_level
            user.preferred_language = preferred_language
            db.flush()

            if "user" in st.session_state and st.session_state.user.get("id") == user_id:
                st.session_state.user["full_name"] = full_name
                st.session_state.user["bio"] = bio
                st.session_state.user["learning_level"] = learning_level
                st.session_state.user["preferred_language"] = preferred_language
            return True


def init_session():
    """Initialize Streamlit session state keys."""
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "user" not in st.session_state:
        # Default to pre-logged in student for seamless first experience or allow switching
        st.session_state.user = {
            "id": 1,
            "username": "student",
            "email": "student@edugenius.ai",
            "full_name": "Alex Rivera",
            "role": "student",
            "learning_level": "Intermediate",
            "preferred_language": "en",
            "total_points": 350,
            "current_streak": 4,
            "highest_streak": 7,
            "bio": "Computer Science undergraduate passionate about AI and Systems Engineering."
        }
        st.session_state.authenticated = True
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Home"
    if "theme_mode" not in st.session_state:
        st.session_state.theme_mode = "Dark"
