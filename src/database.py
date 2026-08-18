"""
SQL Database Manager for Customer Churn Intelligence & Retention Platform
Handles SQLite persistence for Users, Roles, Customer Retention Cases, Audit Logs, and Campaigns.
"""

import sqlite3
import hashlib
import os
import secrets
from datetime import datetime
from typing import Optional, Dict, List, Any, Tuple

# Database file path
DB_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'database'))
DB_PATH = os.path.join(DB_DIR, 'churn_platform.db')


def get_connection() -> sqlite3.Connection:
    """Get a SQLite database connection with row factory enabled."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    """Hash password using PBKDF2-HMAC-SHA256 with a secure random salt."""
    if not salt:
        salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    )
    return key.hex(), salt


def verify_password(stored_hash: str, salt: str, password_attempt: str) -> bool:
    """Verify password attempt against stored PBKDF2 hash."""
    attempt_hash, _ = hash_password(password_attempt, salt)
    return secrets.compare_digest(stored_hash, attempt_hash)


def init_db():
    """Initialize database tables with schema and seed initial demo users."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        salt TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('Admin', 'Executive', 'Retention Specialist', 'Data Analyst')),
        avatar TEXT DEFAULT '👤',
        is_active INTEGER DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_login DATETIME
    )
    """)

    # 2. Audit Logs Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT NOT NULL,
        action TEXT NOT NULL,
        details TEXT,
        ip_address TEXT DEFAULT '127.0.0.1',
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    )
    """)

    # 3. Customer Retention Cases Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customer_cases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        assigned_to TEXT NOT NULL,
        customer_id TEXT NOT NULL,
        gender TEXT,
        tenure INTEGER,
        contract TEXT,
        monthly_charges REAL,
        total_charges REAL,
        internet_service TEXT,
        payment_method TEXT,
        churn_probability REAL NOT NULL,
        risk_tier TEXT NOT NULL,
        recommended_action TEXT,
        action_taken TEXT,
        case_status TEXT NOT NULL DEFAULT 'Open' CHECK(case_status IN ('Open', 'In Review', 'Contacted', 'Retained', 'Lost')),
        notes TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    )
    """)

    # 4. Retention Campaigns Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS retention_campaigns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        target_tier TEXT NOT NULL,
        discount_pct REAL DEFAULT 0,
        perk_bundle TEXT,
        status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Paused', 'Completed')),
        created_by TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()

    # Seed Default Accounts if users table is empty
    cursor.execute("SELECT COUNT(*) as count FROM users")
    if cursor.fetchone()['count'] == 0:
        seed_users = [
            ("admin", "admin@telco-ai.com", "Admin123!", "Alex Vance (Admin)", "Admin", "👑"),
            ("executive", "executive@telco-ai.com", "Exec123!", "Elena Rostova (VP of Revenue)", "Executive", "💼"),
            ("agent", "agent@telco-ai.com", "Agent123!", "Marcus Brody (Retention Lead)", "Retention Specialist", "🎧"),
            ("analyst", "analyst@telco-ai.com", "Analyst123!", "Sarah Chen (Data Scientist)", "Data Analyst", "📈")
        ]
        for uname, email, pwd, fname, role, avatar in seed_users:
            pwd_hash, salt = hash_password(pwd)
            cursor.execute("""
                INSERT INTO users (username, email, password_hash, salt, full_name, role, avatar)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (uname, email, pwd_hash, salt, fname, role, avatar))
        
        # Log system initialization
        cursor.execute("""
            INSERT INTO audit_logs (username, action, details)
            VALUES ('SYSTEM', 'INIT_DATABASE', 'Initialized schema and seeded 4 default role-based accounts')
        """)
        conn.commit()

    # Seed initial demo campaigns if empty
    cursor.execute("SELECT COUNT(*) as count FROM retention_campaigns")
    if cursor.fetchone()['count'] == 0:
        seed_campaigns = [
            ("Annual Contract Upgrade Plus", "High", 15.0, "15% off monthly fee + Free VIP Tech Support for 1 year", "Active", "admin"),
            ("Autopay Switch Incentive", "Medium", 5.0, "One-time $10 bill credit for switching to Credit Card Autopay", "Active", "admin"),
            ("Fiber Onboarding Care Call", "High", 0.0, "Dedicated CS Check-in within 30 days of installation", "Active", "agent")
        ]
        cursor.executemany("""
            INSERT INTO retention_campaigns (title, target_tier, discount_pct, perk_bundle, status, created_by)
            VALUES (?, ?, ?, ?, ?, ?)
        """, seed_campaigns)
        conn.commit()

    conn.close()


# ------------------ USER CRUD OPERATIONS ------------------

def authenticate_user(username_or_email: str, password_attempt: str) -> Optional[Dict[str, Any]]:
    """Authenticate user with username/email and password."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM users 
        WHERE (username = ? OR email = ?) AND is_active = 1
    """, (username_or_email.strip(), username_or_email.strip().lower()))
    user = cursor.fetchone()
    
    if user:
        if verify_password(user['password_hash'], user['salt'], password_attempt):
            # Update last login
            cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (user['id'],))
            conn.commit()
            log_audit(user['id'], user['username'], "LOGIN_SUCCESS", f"User logged in as {user['role']}")
            user_dict = dict(user)
            conn.close()
            return user_dict
        else:
            log_audit(user['id'], user['username'], "LOGIN_FAILED", "Invalid password attempt")
    else:
        log_audit(None, username_or_email, "LOGIN_FAILED", "User not found or account deactivated")

    conn.close()
    return None


def register_user(username: str, email: str, password: str, full_name: str, role: str = "Retention Specialist", avatar: str = "👤") -> Tuple[bool, str]:
    """Register a new user in the SQL database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check duplicate
    cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username.strip(), email.strip().lower()))
    if cursor.fetchone():
        conn.close()
        return False, "Username or Email already registered."
    
    pwd_hash, salt = hash_password(password)
    try:
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, salt, full_name, role, avatar)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (username.strip(), email.strip().lower(), pwd_hash, salt, full_name.strip(), role, avatar))
        conn.commit()
        new_id = cursor.lastrowid
        log_audit(new_id, username, "USER_REGISTERED", f"Created account with role {role}")
        conn.close()
        return True, "Account registered successfully! You may now sign in."
    except Exception as e:
        conn.close()
        return False, f"Database error: {str(e)}"


def get_all_users() -> List[Dict[str, Any]]:
    """Retrieve all users for the Admin console."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, full_name, role, avatar, is_active, created_at, last_login FROM users ORDER BY id ASC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def update_user_status(user_id: int, is_active: int, admin_username: str) -> bool:
    """Toggle user active state (Admin operation)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_active = ? WHERE id = ?", (is_active, user_id))
    conn.commit()
    log_audit(user_id, admin_username, "STATUS_CHANGE", f"Updated user ID {user_id} active status to {is_active}")
    conn.close()
    return True


def update_user_role(user_id: int, new_role: str, admin_username: str) -> bool:
    """Change user role (Admin operation)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, user_id))
    conn.commit()
    log_audit(user_id, admin_username, "ROLE_CHANGE", f"Changed role for user ID {user_id} to {new_role}")
    conn.close()
    return True


def reset_user_password(user_id: int, new_password: str, admin_username: str) -> bool:
    """Reset user password (Admin / User operation)."""
    pwd_hash, salt = hash_password(new_password)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET password_hash = ?, salt = ? WHERE id = ?", (pwd_hash, salt, user_id))
    conn.commit()
    log_audit(user_id, admin_username, "PASSWORD_RESET", f"Password reset for user ID {user_id}")
    conn.close()
    return True


def update_user_profile(user_id: int, full_name: str, avatar: str) -> bool:
    """Update profile details (name, avatar)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET full_name = ?, avatar = ? WHERE id = ?", (full_name.strip(), avatar, user_id))
    conn.commit()
    conn.close()
    return True


# ------------------ AUDIT LOG OPERATIONS ------------------

def log_audit(user_id: Optional[int], username: str, action: str, details: str, ip: str = "127.0.0.1"):
    """Insert a new audit record into the SQL audit log."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO audit_logs (user_id, username, action, details, ip_address)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, username, action, details, ip))
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_audit_logs(limit: int = 50) -> List[Dict[str, Any]]:
    """Fetch recent audit logs for Admin / Security review."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, username, action, details, ip_address, timestamp 
        FROM audit_logs 
        ORDER BY timestamp DESC 
        LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


# ------------------ CUSTOMER RETENTION CASES ------------------

def save_customer_case(
    user_id: Optional[int],
    assigned_to: str,
    customer_id: str,
    gender: str,
    tenure: int,
    contract: str,
    monthly_charges: float,
    total_charges: float,
    internet_service: str,
    payment_method: str,
    churn_probability: float,
    risk_tier: str,
    recommended_action: str,
    action_taken: str,
    case_status: str,
    notes: str
) -> int:
    """Save an evaluated customer case to the SQL database for follow-up."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO customer_cases (
            user_id, assigned_to, customer_id, gender, tenure, contract,
            monthly_charges, total_charges, internet_service, payment_method,
            churn_probability, risk_tier, recommended_action, action_taken,
            case_status, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id, assigned_to, customer_id, gender, tenure, contract,
        monthly_charges, total_charges, internet_service, payment_method,
        churn_probability, risk_tier, recommended_action, action_taken,
        case_status, notes
    ))
    conn.commit()
    case_id = cursor.lastrowid
    log_audit(user_id, assigned_to, "SAVE_CUSTOMER_CASE", f"Saved Case #{case_id} for Customer {customer_id} (Risk: {churn_probability:.1%})")
    conn.close()
    return case_id


def get_customer_cases(status_filter: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retrieve saved customer cases with optional status filter."""
    conn = get_connection()
    cursor = conn.cursor()
    if status_filter and status_filter != "All":
        cursor.execute("""
            SELECT * FROM customer_cases 
            WHERE case_status = ? 
            ORDER BY created_at DESC
        """, (status_filter,))
    else:
        cursor.execute("SELECT * FROM customer_cases ORDER BY created_at DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def update_case_status(case_id: int, new_status: str, action_taken: str, username: str) -> bool:
    """Update case status and resolution notes."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE customer_cases 
        SET case_status = ?, action_taken = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (new_status, action_taken, case_id))
    conn.commit()
    log_audit(None, username, "UPDATE_CASE_STATUS", f"Updated Case #{case_id} status to '{new_status}'")
    conn.close()
    return True


# ------------------ CAMPAIGNS ------------------

def get_campaigns() -> List[Dict[str, Any]]:
    """Fetch all active retention campaigns."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM retention_campaigns ORDER BY created_at DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def create_campaign(title: str, target_tier: str, discount_pct: float, perk_bundle: str, created_by: str) -> bool:
    """Create a new retention campaign."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO retention_campaigns (title, target_tier, discount_pct, perk_bundle, created_by)
        VALUES (?, ?, ?, ?, ?)
    """, (title, target_tier, discount_pct, perk_bundle, created_by))
    conn.commit()
    log_audit(None, created_by, "CREATE_CAMPAIGN", f"Created campaign '{title}' for {target_tier} risk tier")
    conn.close()
    return True


# Initialize database on module load
init_db()
