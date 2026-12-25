
"""
Database module for the Group 3 Password Manager.

Provides local SQLite storage for authentication
data and encrypted passwords.
"""

import sqlite3
import sys
from pathlib import Path


if getattr(sys, "frozen", False):
    DB_PATH = Path(sys.executable).parent / "password_manager.db"
else:
    DB_PATH = Path(__file__).resolve().parent.parent / "password_manager.db"


def connect_database():
    """Create a connection to the local database."""
    return sqlite3.connect(DB_PATH)


def initialise_database():
    """Create the required database tables."""
    connection = connect_database()

    try:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS master_account (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    password_hash BLOB NOT NULL,
                    password_salt BLOB NOT NULL,
                    encryption_salt BLOB NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS passwords (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    website TEXT NOT NULL,
                    username TEXT NOT NULL,
                    encrypted_password BLOB NOT NULL
                )
            """)
    finally:
        connection.close()


def save_master_account(password_hash, password_salt, encryption_salt):
    """Store master password verification data."""
    connection = connect_database()

    try:
        with connection:
            connection.execute("""
                INSERT INTO master_account (
                    id,
                    password_hash,
                    password_salt,
                    encryption_salt
                )
                VALUES (1, ?, ?, ?)
            """, (password_hash, password_salt, encryption_salt))
    finally:
        connection.close()


def get_master_account():
    """Retrieve master password verification data."""
    connection = connect_database()

    try:
        return connection.execute("""
            SELECT password_hash, password_salt, encryption_salt
            FROM master_account
            WHERE id = 1
        """).fetchone()
    finally:
        connection.close()


def add_password(website, username, encrypted_password):
    """Store an encrypted password in the database."""
    connection = connect_database()

    try:
        with connection:
            cursor = connection.execute("""
                INSERT INTO passwords (
                    website,
                    username,
                    encrypted_password
                )
                VALUES (?, ?, ?)
            """, (website, username, encrypted_password))

            return cursor.lastrowid
    finally:
        connection.close()


def get_passwords():
    """Retrieve all stored password records."""
    connection = connect_database()

    try:
        return connection.execute("""
            SELECT id, website, username, encrypted_password
            FROM passwords
            ORDER BY id
        """).fetchall()
    finally:
        connection.close()


def get_password(record_id):
    """Retrieve a single password record."""
    connection = connect_database()

    try:
        return connection.execute("""
            SELECT id, website, username, encrypted_password
            FROM passwords
            WHERE id = ?
        """, (record_id,)).fetchone()
    finally:
        connection.close()


def update_password(record_id, website, username, encrypted_password):
    """Update an existing encrypted password record."""
    connection = connect_database()

    try:
        with connection:
            cursor = connection.execute("""
                UPDATE passwords
                SET website = ?,
                    username = ?,
                    encrypted_password = ?
                WHERE id = ?
            """, (
                website,
                username,
                encrypted_password,
                record_id
            ))

            return cursor.rowcount == 1
    finally:
        connection.close()


def delete_password(record_id):
    """Delete a password record from the database."""
    connection = connect_database()

    try:
        with connection:
            cursor = connection.execute("""
                DELETE FROM passwords
                WHERE id = ?
            """, (record_id,))

            return cursor.rowcount == 1
    finally:
        connection.close()

