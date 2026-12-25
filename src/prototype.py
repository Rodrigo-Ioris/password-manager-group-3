
"""
Encrypted storage prototype for the Group 3 Password Manager.

Demonstrates master password verification, encryption,
SQLite storage and password recovery using fictional data.
"""

from pathlib import Path
from tempfile import TemporaryDirectory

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


def run_demo():
    """Demonstrate the encrypted storage process."""

    print("=" * 50)
    print("PASSWORD MANAGER - GROUP 3")
    print("Encrypted Storage Prototype")
    print("=" * 50)

    # Initialise the demonstration database
    database.initialise_database()

    # Fictional credentials for testing only
    master_password = "DemoMaster2026!"
    sample_password = "ExamplePassword123!"

    # Generate separate salts
    password_salt = generate_salt()
    encryption_salt = generate_salt()

    # Create and store the master password hash
    password_hash = hash_master_password(
        master_password,
        password_salt
    )

    database.save_master_account(
        password_hash,
        password_salt,
        encryption_salt
    )

    print("\n[1] Master account created successfully.")

    # Retrieve authentication data from SQLite
    stored_hash, stored_salt, stored_key_salt = (
        database.get_master_account()
    )

    # Verify the master password
    if not verify_master_password(
        master_password,
        stored_salt,
        stored_hash
    ):
        raise RuntimeError("Master password verification failed.")

    print("[2] Master password verified successfully.")

    # Derive the encryption key
    key = derive_encryption_key(
        master_password,
        stored_key_salt
    )

    print("[3] Encryption key generated.")

    # Encrypt the sample password
    encrypted_password = encrypt_password(
        sample_password,
        key
    )

    print("[4] Sample password encrypted.")

    # Store encrypted data
    database.add_password(
        "example.com",
        "demo_user",
        encrypted_password
    )

    print("[5] Encrypted password saved to SQLite.")

    # Retrieve the encrypted password
    records = database.get_passwords()
    record = records[0]

    stored_password = record[3]

    print("\n--- DATABASE RECORD ---")
    print("Website:", record[1])
    print("Username:", record[2])
    print("Encrypted password:", stored_password.decode())

    # Confirm the stored value is not plain text
    if stored_password == sample_password.encode("utf-8"):
        raise RuntimeError("Password stored in plain text.")

    # Recover the original password
    recovered_password = decrypt_password(
        stored_password,
        key
    )

    if recovered_password != sample_password:
        raise RuntimeError("Password recovery failed.")

    print("\n--- DECRYPTION TEST ---")
    print("Recovered password:", recovered_password)
    print("[PASS] Correct password recovered.")

    # Test incorrect master password
    wrong_password = "IncorrectMasterPassword"

    if verify_master_password(
        wrong_password,
        stored_salt,
        stored_hash
    ):
        raise RuntimeError("Incorrect password accepted.")

    print("[PASS] Incorrect master password rejected.")

    # Test decryption using an incorrect key
    wrong_key = derive_encryption_key(
        wrong_password,
        stored_key_salt
    )

    try:
        decrypt_password(stored_password, wrong_key)
    except InvalidToken:
        print("[PASS] Decryption with incorrect key rejected.")
    else:
        raise RuntimeError("Incorrect encryption key accepted.")

    print("\n" + "=" * 50)
    print("PROTOTYPE COMPLETED SUCCESSFULLY")
    print("=" * 50)


def main():
    """Run the prototype using an isolated temporary database."""

    original_path = database.DB_PATH

    with TemporaryDirectory() as temp_directory:
        database.DB_PATH = (
            Path(temp_directory) / "prototype.db"
        )

        try:
            run_demo()
        finally:
            database.DB_PATH = original_path


if __name__ == "__main__":
    main()
