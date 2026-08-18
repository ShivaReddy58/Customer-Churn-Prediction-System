"""
Authentication & Role-Based Access Control (RBAC) Module
Manages Streamlit user session, login state, permissions, and demo personas.
"""

import streamlit as st
from typing import Optional, Dict, Any, List
from src.database import (
    authenticate_user,
    register_user,
    update_user_profile,
    reset_user_password,
    log_audit
)

# Role definitions & descriptions
ROLES = {
    "Admin": {
        "icon": "👑",
        "description": "Full administrative access: User management, SQL audit logs, DB operations, Model analytics",
        "permissions": ["view_all", "edit_users", "view_audit_logs", "manage_campaigns", "predict", "export_data"]
    },
    "Executive": {
        "icon": "💼",
        "description": "High-level strategic oversight: Revenue at risk, Churn ROI KPIs, Campaign performance",
        "permissions": ["view_all", "view_executive_kpis", "view_reports", "predict"]
    },
    "Retention Specialist": {
        "icon": "🎧",
        "description": "Front-line customer success: Individual risk evaluation, What-If simulator, Action scripts, Case management",
        "permissions": ["predict", "simulate", "save_cases", "manage_cases", "export_data"]
    },
    "Data Analyst": {
        "icon": "📈",
        "description": "Model exploration: Bulk cohort scoring, Feature importance, ROC-AUC metrics, CSV dataset exports",
        "permissions": ["predict", "bulk_analysis", "model_insights", "export_data"]
    }
}


def init_session_state():
    """Ensure authentication and app-wide session variables are initialized."""
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "user" not in st.session_state:
        st.session_state.user = None
    if "active_tab" not in st.session_state:
        st.session_state.active_tab = "Platform Overview"
    if "baseline" not in st.session_state:
        st.session_state.baseline = None
    if "last_analyzed_customer" not in st.session_state:
        st.session_state.last_analyzed_customer = None


def login(username_or_email: str, password: str) -> bool:
    """Attempt user login and set session variables."""
    user = authenticate_user(username_or_email, password)
    if user:
        st.session_state.authenticated = True
        st.session_state.user = user
        return True
    return False


def login_as_demo(role_name: str) -> bool:
    """Quick 1-Click login helper for evaluation and demo purposes."""
    demo_creds = {
        "Admin": ("admin", "Admin123!"),
        "Executive": ("executive", "Exec123!"),
        "Retention Specialist": ("agent", "Agent123!"),
        "Data Analyst": ("analyst", "Analyst123!")
    }
    if role_name in demo_creds:
        uname, pwd = demo_creds[role_name]
        return login(uname, pwd)
    return False


def logout():
    """Log out current user and clear sensitive session data."""
    if st.session_state.user:
        log_audit(
            st.session_state.user.get('id'),
            st.session_state.user.get('username', 'Unknown'),
            "LOGOUT",
            "User logged out manually"
        )
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.baseline = None
    st.session_state.last_analyzed_customer = None


def get_current_user() -> Optional[Dict[str, Any]]:
    """Retrieve active user dictionary from session."""
    return st.session_state.get("user")


def has_permission(permission: str) -> bool:
    """Check if current logged-in user has specific permission."""
    user = get_current_user()
    if not user:
        return False
    role = user.get("role", "Retention Specialist")
    role_perms = ROLES.get(role, {}).get("permissions", [])
    return permission in role_perms or "view_all" in role_perms


def is_admin() -> bool:
    """Check if the current logged-in user is an Admin."""
    user = get_current_user()
    return user is not None and user.get("role") == "Admin"
