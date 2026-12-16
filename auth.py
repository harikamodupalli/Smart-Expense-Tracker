import hashlib
import hmac
import secrets
import streamlit as st
from database import create_user, get_user_by_username


def hash_password(password):
    # PBKDF2 is a password-hashing method; a random salt is stored with the hash.
    salt = secrets.token_bytes(16)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return salt.hex() + "$" + key.hex()


def verify_password(password, stored_hash):
    try:
        salt_hex, key_hex = stored_hash.split("$")
        salt = bytes.fromhex(salt_hex)
        expected_key = bytes.fromhex(key_hex)
        actual_key = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, 200_000
        )
        return hmac.compare_digest(actual_key, expected_key)
    except (ValueError, TypeError):
        return False


def register_user(username, password):
    username = username.strip()
    if len(username) < 3:
        return False, "Username must contain at least 3 characters."
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."
    if create_user(username, hash_password(password)):
        return True, "Account created. You can now log in."
    return False, "This username already exists."


def login_user(username, password):
    user = get_user_by_username(username.strip())
    if user and verify_password(password, user["password_hash"]):
        st.session_state.user_id = user["id"]
        st.session_state.username = user["username"]
        return True
    return False
