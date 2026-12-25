 # Password Manager - Group 3

Desktop password manager application developed as a group project for **Software Engineering (CPU5005)** at Bath Spa University.

The client requested a simple desktop application where a user can securely store and manage passwords. The project focuses on software engineering, security and project management.

## Project Goals

- Provide secure login and logout functionality.
- Store and manage passwords locally.
- Protect stored passwords through encryption.
- Maintain a simple and user-friendly desktop interface.
- Deliver the agreed project requirements without unnecessary complexity.

## Team and Roles

| Member | Role |
|---|---|
| Rodrigo | Project manager, tester / reviewer |
| Vanessa | Requirements lead |
| Andreea | Design lead |
| Danilo | Developer |

Each role has a backup, listed in the meeting minutes.

## Implemented Features

### Must Have

- Master account registration.
- Master password authentication.
- Login and logout.
- Add, view, edit and delete password entries.
- Encrypted password storage.
- Persistent local SQLite database.

### Should Have

- Password search by website or username.
- Automatic vault locking after five minutes of inactivity.
- Master password authentication after automatic locking.

### Could Have - Future Improvements

- Password generator.
- Password categories.

These optional features are not included in the current implementation.

## Technology

- **Language:** Python 3.10 or later
- **GUI framework:** Tkinter
- **Storage:** SQLite
- **Encryption:** Cryptography
- **Testing:** unittest
- **Version control:** Git and GitHub
- **Target platform:** Windows

## Security Implementation

- PBKDF2-HMAC-SHA256 for master password hashing and encryption key derivation.
- 600,000 PBKDF2 iterations.
- Separate randomly generated 16-byte salts.
- Fernet authenticated encryption for stored passwords.
- Encryption keys are not permanently stored.
- Parameterised SQLite queries.
- Password masking within the dashboard.
- Automatic vault locking after five minutes of inactivity.
- Active encryption key references are cleared upon logout.

## Installation

### Download the Windows executable

Download the latest Windows release:

[Download Password Manager v1.0](https://github.com/Rodrigo-Ioris/password-manager-group-3/releases/tag/v1.0)

1. Download `PasswordManager.exe` from the Assets section.
2. Save it in a writable folder on your Windows computer.
3. Double-click the executable to launch the application.
4. Create a master account and log in.

No separate Python installation is required.

The SQLite database is automatically created in the same
folder as the executable.

### 1. Clone the Repository

```bash
git clone https://github.com/Rodrigo-Ioris/password-manager-group-3.git
cd password-manager-group-3
```

### 2. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Run the Application

```bash
python -m src.main
```

The SQLite database is created automatically when the application starts.

## How to Use

1. Launch the application.
2. Create a master account on first use.
3. Choose a master password containing at least 15 characters.
4. Unlock the vault using the master password.
5. Add, view, edit or delete password entries.
6. Use the search field to locate saved entries.
7. Log out when finished.

The application automatically locks after five minutes of inactivity.

## Repository Structure

```text
password-manager-group-3/
|-- src/
|   |-- main.py
|   |-- security.py
|   |-- database.py
|   |-- prototype.py
|-- docs/
|   |-- security_decisions.md
|-- tests/
|   |-- test_security.py
|-- .gitignore
|-- requirements.txt
|-- README.md
```

## Testing

### Automated Security Tests

Run the automated tests using:

```bash
python -m unittest discover -s tests -v
```

| Test | Result |
|---|---|
| Correct master password and decryption | PASS |
| Encrypted database storage | PASS |
| Incorrect master password rejection | PASS |

Total: 3 automated tests passed.

### Manual Functional Testing

| Functionality | Result |
|---|---|
| Master account registration | PASS |
| Login | PASS |
| Add password | PASS |
| View password | PASS |
| Edit password | PASS |
| Delete password | PASS |
| Logout | PASS |
| Database persistence | PASS |
| Password search | PASS |
| Automatic vault locking | PASS |
| Keyboard and mouse activity detection | PASS |
| Dialog closure during automatic locking | PASS |
| Authentication after automatic locking | PASS |

Manual testing was performed during development. Dedicated automated tests for search and automatic locking are not included in the current test suite.

## Security Limitations

- The application supports a single local user.
- Forgotten master passwords cannot be recovered.
- Website names and usernames are stored as readable metadata.
- Passwords are encrypted before database storage.
- Clearing encryption key references does not guarantee immediate memory zeroisation.
- Cloud synchronisation, browser integration and autofill are outside the project scope.
- The application is an academic prototype and has not undergone an independent security audit.

## Ways of Working

- **Branches:** main is the stable version. Each feature or fix is developed in its own branch.
- **Reviews:** pull requests are reviewed by another team member before merging.
- **Commits:** short and descriptive commit messages.
- **Tasks:** tracked using GitHub Issues and Projects.
- **Meetings:** weekly meetings with minutes stored in Microsoft Teams.
- **Documents:** requirements, design, risk register and reports are stored in Microsoft Teams.

## Project Documents

- **Requirements:** Teams > Documents > Requirements
- **Design:** Teams > Documents > Design
- **Risk register:** Teams > Documents > Risk
- **Reports:** Teams > Documents > Reports
- **Security decisions:** docs/security_decisions.md

## Project Status

Core development and developer functional testing are complete.

The implemented features have been submitted through pull requests and are awaiting final team review and integration.

## Technical References

- [Python Documentation](https://docs.python.org/3/)
- [Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Cryptography Documentation](https://cryptography.io/en/latest/)
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## Academic Project

**University:** Bath Spa University

**Module:** Software Engineering (CPU5005)

**Team:** Group 3
