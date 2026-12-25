# Security Decisions – Password Manager

**Project:** Password Manager – Group 3  
**Module:** Software Engineering (CPU5005)  
**University:** Bath Spa University  
**Author:** Danilo  
**Version:** 1.0  
**Date:** 3 December 2026  
**Status:** Proposed – awaiting peer review

## 1. Purpose

This document describes the security decisions for the desktop password manager. The aim is to protect stored passwords while keeping the application simple and within the agreed project scope.

These decisions also address risk R3, identified in the Project Initiation Document (PID), concerning insecure password storage.

## 2. Master Password

The master password will never be stored in plain text.

PBKDF2-HMAC-SHA256 will be used to produce a password verification hash with a randomly generated 16-byte salt and 600,000 iterations.

PBKDF2 was selected because it is widely supported, straightforward to implement and suitable for the technical requirements of this project. Although Argon2id is generally preferred by OWASP, PBKDF2 provides a practical alternative for this educational application (OWASP, n.d.).

The verification hash and salt will be stored in the local database.

## 3. Encryption Key Derivation

The encryption key will be derived from the master password using PBKDF2-HMAC-SHA256 with a separate random 16-byte salt and 600,000 iterations.

The derived 32-byte key will be encoded in the format required by Fernet.

The encryption key will never be saved to the database or written to a file. It will only be retained during an authenticated session.

The separate salt will be stored in the database because it is required to regenerate the same encryption key when the user logs in again.

## 4. Password Encryption and Storage

Stored passwords will be encrypted using Fernet from the Python cryptography library.

Fernet provides authenticated symmetric encryption, protecting the confidentiality and integrity of stored passwords (Cryptography, n.d.).

SQLite will be used as the local database because it is lightweight, does not require a separate database server and is supported by Python (Python Software Foundation, n.d.).

Passwords will be encrypted before being inserted into the database and decrypted only when required by an authenticated user.

## 5. Automatic Lock

The application should automatically lock after five minutes of user inactivity.

When the application locks, the user must enter the master password again before accessing stored passwords.

A temporary delay after repeated unsuccessful login attempts may also be considered if development time allows. This would discourage repeated login attempts through the application, but would not prevent offline attacks against a copied database.

## 6. Logout and Session Security

When the user logs out, the application will:

- End the authenticated session.
- Remove references to the encryption key.
- Clear displayed passwords and sensitive input fields.
- Release references to decrypted passwords.
- Return the user to the login screen.

Python does not guarantee that sensitive data is immediately or securely erased from physical memory. This is a known limitation of the implementation.

## 7. Known Limitations

- The application supports a single user.
- There is no master password recovery mechanism.
- Data is stored locally on the user's computer.
- Cloud synchronisation and browser integration are outside the project scope.
- Database metadata may remain readable unless separately encrypted.
- The application cannot fully protect against malware or a compromised operating system.
- Real passwords must not be used during development or committed to GitHub.

## 8. Security Validation

A small encrypted storage prototype will be developed to validate the proposed approach.

Automated tests will verify that:

- An encrypted password can be recovered using the correct master password.
- An incorrect master password cannot decrypt the stored password.
- Passwords are not stored in plain text in the SQLite database.

The implementation will be reviewed by another team member before being merged into the main branch.

## References

Cryptography (n.d.) *Fernet (symmetric encryption).* Available at: https://cryptography.io/en/latest/fernet/

Cryptography (n.d.) *Key derivation functions.* Available at: https://cryptography.io/en/latest/hazmat/primitives/key-derivation-functions/

OWASP (n.d.) *Password Storage Cheat Sheet.* Available at: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html

Python Software Foundation (n.d.) *sqlite3 — DB-API 2.0 interface for SQLite databases.* Available at: https://docs.python.org/3/library/sqlite3.html