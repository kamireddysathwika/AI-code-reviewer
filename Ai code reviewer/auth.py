import os
import re
import sqlite3
import hashlib
import hmac
import smtplib
from email.message import EmailMessage
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

DB_PATH = Path(__file__).with_name("users.db")


def _connect():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    connection.commit()
    return connection


def _hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310000)
    return salt.hex() + "$" + digest.hex()


def _verify_password(password, stored_hash):
    try:
        salt_hex, digest_hex = stored_hash.split("$", 1)
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 310000
        )
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def create_user(email, password):
    email = email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Please enter a valid email address."
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    connection = _connect()
    try:
        connection.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)",
            (email, _hash_password(password)),
        )
        connection.commit()
        return True, "Account created successfully. Please log in."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."
    finally:
        connection.close()


def authenticate_user(email, password):
    connection = _connect()
    try:
        row = connection.execute(
            "SELECT password_hash FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
        return bool(row and _verify_password(password, row[0]))
    finally:
        connection.close()


def send_email_notification(recipient, subject, body):
    """Send an email using SMTP settings stored in the environment."""
    host = os.getenv("SMTP_HOST", "").strip()
    port = int(os.getenv("SMTP_PORT", "587"))
    sender = os.getenv("SMTP_EMAIL", "").strip()
    app_password = os.getenv("SMTP_PASSWORD", "").strip()

    if not all([host, sender, app_password]):
        return False, (
            "Email is not configured. Add SMTP_HOST, SMTP_PORT, "
            "SMTP_EMAIL and SMTP_PASSWORD to your .env file."
        )

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = recipient
    message.set_content(body)

    try:
        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=20) as server:
                server.login(sender, app_password)
                server.send_message(message)
        else:
            with smtplib.SMTP(host, port, timeout=20) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(sender, app_password)
                server.send_message(message)
        return True, "Email notification sent."
    except Exception as exc:
        return False, f"Email could not be sent: {exc}"


def show_authentication():
    """Render login/signup screen; return True only after successful login."""
    st.markdown(
        "<h1 style='text-align:center'>🔐 AI Code Reviewer</h1>"
        "<p style='text-align:center;color:gray'>Sign in to review and improve your code</p>",
        unsafe_allow_html=True,
    )
    left, center, right = st.columns([1, 1.2, 1])
    with center:
        login_tab, signup_tab = st.tabs(["Login", "Create Account"])

        with login_tab:
            with st.form("login_form"):
                email = st.text_input("Email address", key="login_email")
                password = st.text_input("Password", type="password", key="login_password")
                submitted = st.form_submit_button("Login", use_container_width=True)
            if submitted:
                if authenticate_user(email, password):
                    st.session_state.authenticated = True
                    st.session_state.user_email = email.strip().lower()
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

        with signup_tab:
            with st.form("signup_form"):
                new_email = st.text_input("Email address", key="signup_email")
                new_password = st.text_input(
                    "Password (minimum 8 characters)", type="password", key="signup_password"
                )
                confirm_password = st.text_input(
                    "Confirm password", type="password", key="confirm_password"
                )
                create_clicked = st.form_submit_button(
                    "Create Account", use_container_width=True
                )
            if create_clicked:
                if new_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    ok, message = create_user(new_email, new_password)
                    if ok:
                        st.success(message)
                    else:
                        st.error(message)
    return bool(st.session_state.get("authenticated", False))
