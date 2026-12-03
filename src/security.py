
"""
Security module for the Group 3 Password Manager.

Provides master password verification, key derivation,
and authenticated password encryption.
"""

import os
import base64
import hashlib
import hmac

from cryptography.fernet import Fernet


# Security configuration
ITERATIONS = 600_000
SALT_SIZE = 16
KEY_SIZE = 32


def generate_salt() -> bytes:
    """Generate a cryptographically secure random salt."""
    return os.urandom(SALT_SIZE)


def hash_master_password(password: str, salt: bytes) -> bytes:
    """Generate a secure hash of the master password."""
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS,
        dklen=KEY_SIZE
    )


def verify_master_password(
    password: str,
    salt: bytes,
    stored_hash: bytes
) -> bool:
    """Verify the supplied master password."""
    calculated_hash = hash_master_password(password, salt)

    return hmac.compare_digest(calculated_hash, stored_hash)


def derive_encryption_key(password: str, salt: bytes) -> bytes:
    """Derive a Fernet encryption key from the master password."""
    key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS,
        dklen=KEY_SIZE
    )

    return base64.urlsafe_b64encode(key)


def encrypt_password(password: str, key: bytes) -> bytes:
    """Encrypt a password before storing it."""
    fernet = Fernet(key)

    return fernet.encrypt(password.encode("utf-8"))


def decrypt_password(encrypted_password: bytes, key: bytes) -> str:
    """Decrypt a password using the correct encryption key."""
    fernet = Fernet(key)

    return fernet.decrypt(encrypted_password).decode("utf-8")
