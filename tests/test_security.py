
"""
Automated security tests for the Group 3 Password Manager.

Tests password verification, encryption, decryption
and encrypted SQLite storage.
"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from cryptography.fernet import InvalidToken

from src import database
from src.security import (
    generate_salt,
    hash_master_password,
    verify_master_password,
    derive_encryption_key,
    encrypt_password,
    decrypt_password
)


class TestSecurity(unittest.TestCase):

    def setUp(self):
        """Prepare fictional credentials for each test."""
        self.master_password = "DemoMaster2026!"
        self.sample_password = "ExamplePassword123!"
        self.password_salt = generate_salt()
        self.encryption_salt = generate_salt()

        self.key = derive_encryption_key(
            self.master_password,
            self.encryption_salt
        )

    def test_correct_master_password_and_decryption(self):
        """Verify the correct master password and recover data."""

        password_hash = hash_master_password(
            self.master_password,
            self.password_salt
        )

        self.assertTrue(
            verify_master_password(
                self.master_password,
                self.password_salt,
                password_hash
            )
        )

        encrypted = encrypt_password(
            self.sample_password,
            self.key
        )

        recovered = decrypt_password(
            encrypted,
            self.key
        )

        self.assertEqual(
            recovered,
            self.sample_password
        )

    def test_incorrect_master_password(self):
        """Reject incorrect master passwords and encryption keys."""

        wrong_password = "IncorrectPassword"

        password_hash = hash_master_password(
            self.master_password,
            self.password_salt
        )

        self.assertFalse(
            verify_master_password(
                wrong_password,
                self.password_salt,
                password_hash
            )
        )

        wrong_key = derive_encryption_key(
            wrong_password,
            self.encryption_salt
        )

        encrypted = encrypt_password(
            self.sample_password,
            self.key
        )

        with self.assertRaises(InvalidToken):
            decrypt_password(encrypted, wrong_key)

    def test_encrypted_database_storage(self):
        """Ensure SQLite stores encrypted rather than plain text."""

        with TemporaryDirectory() as temp_directory:

            test_db = Path(temp_directory) / "test.db"

            with patch.object(database, "DB_PATH", test_db):

                database.initialise_database()

                encrypted = encrypt_password(
                    self.sample_password,
                    self.key
                )

                database.add_password(
                    "example.com",
                    "demo_user",
                    encrypted
                )

                records = database.get_passwords()

                self.assertEqual(len(records), 1)

                stored_password = records[0][3]

                self.assertEqual(
                    stored_password,
                    encrypted
                )

                self.assertNotIn(
                    self.sample_password.encode("utf-8"),
                    stored_password
                )

                self.assertEqual(
                    decrypt_password(stored_password, self.key),
                    self.sample_password
                )

                self.assertNotIn(
                    self.sample_password.encode("utf-8"),
                    test_db.read_bytes()
                )


if __name__ == "__main__":
    unittest.main()
