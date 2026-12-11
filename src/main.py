
"""
Main application for the Group 3 Password Manager.

Provides master account registration, authentication
and session management using Tkinter.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from src import database
from src.security import (
    generate_salt,
    hash_master_password,
    verify_master_password,
    derive_encryption_key,
    encrypt_password,
    decrypt_password
)

from cryptography.fernet import InvalidToken


class PasswordManagerApp:

    def __init__(self, root):
        self.root = root
        self.encryption_key = None

        # Automatic lock configuration
        self.inactivity_timeout = 300000
        self.inactivity_timer = None

        self.root.title("Password Manager - Group 3")
        self.root.geometry("900x600")
        self.root.minsize(700, 500)
        self.root.configure(bg="#F1F5F9")
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)
                # Monitor user activity
        self.root.bind_all(
            "<KeyPress>",
            self.reset_inactivity_timer,
            add="+"
        )

        self.root.bind_all(
            "<ButtonPress>",
            self.reset_inactivity_timer,
            add="+"
        )

        self.root.bind_all(
            "<Motion>",
            self.reset_inactivity_timer,
            add="+"
        )

        database.initialise_database()

        self.show_login_screen()

    def clear_screen(self):
        """Remove all widgets from the current screen."""
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login_screen(self):
        """Display the master password login screen."""

        self.clear_screen()

        container = tk.Frame(
            self.root,
            bg="#FFFFFF",
            padx=40,
            pady=40
        )

        container.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        tk.Label(
            container,
            text="PASSWORD MANAGER",
            font=("Segoe UI", 22, "bold"),
            bg="#FFFFFF",
            fg="#1E293B"
        ).pack(pady=(0, 10))

        tk.Label(
            container,
            text="Secure your digital life",
            font=("Segoe UI", 11),
            bg="#FFFFFF",
            fg="#64748B"
        ).pack(pady=(0, 30))

        tk.Label(
            container,
            text="Master Password",
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg="#334155"
        ).pack(anchor="w")

        self.password_entry = ttk.Entry(
            container,
            show="*",
            width=35,
            font=("Segoe UI", 12)
        )

        self.password_entry.pack(
            fill="x",
            pady=(8, 20),
            ipady=6
        )

        account_exists = database.get_master_account() is not None

        ttk.Button(
            container,
            text="Unlock Vault",
            command=self.login,
            state="normal" if account_exists else "disabled"
        ).pack(fill="x", ipady=6)

        ttk.Button(
            container,
            text="Create Master Account",
            command=self.register,
            state="disabled" if account_exists else "normal"
        ).pack(fill="x", pady=10, ipady=6)

        tk.Label(
            container,
            text="Encrypted local storage",
            font=("Segoe UI", 9),
            bg="#FFFFFF",
            fg="#64748B"
        ).pack(pady=(20, 0))

        self.password_entry.focus_set()

    def register(self):
        """Create a new master account."""

        if database.get_master_account() is not None:
            messagebox.showerror(
                "Registration Error",
                "A master account already exists."
            )
            return

        password = self.password_entry.get()
        self.password_entry.delete(0, tk.END)

        if len(password) < 15:
            messagebox.showerror(
                "Invalid Password",
                "Use at least 15 characters."
            )
            return

        confirmation = simpledialog.askstring(
            "Confirm Password",
            "Confirm your master password:",
            show="*",
            parent=self.root
        )

        if confirmation is None:
            return

        if password != confirmation:
            messagebox.showerror(
                "Registration Error",
                "Passwords do not match."
            )
            return

        password_salt = generate_salt()
        encryption_salt = generate_salt()

        password_hash = hash_master_password(
            password,
            password_salt
        )

        database.save_master_account(
            password_hash,
            password_salt,
            encryption_salt
        )

        messagebox.showinfo(
            "Account Created",
            "Master account created successfully."
        )

        self.show_login_screen()

    def login(self):
        """Authenticate the user and unlock the vault."""

        account = database.get_master_account()

        if account is None:
            messagebox.showerror(
                "Login Error",
                "Please create a master account first."
            )
            return

        password = self.password_entry.get()
        self.password_entry.delete(0, tk.END)

        stored_hash, password_salt, encryption_salt = account

        if not verify_master_password(
            password,
            password_salt,
            stored_hash
        ):
            messagebox.showerror(
                "Login Failed",
                "Incorrect master password."
            )
            return

        self.encryption_key = derive_encryption_key(
            password,
            encryption_salt
        )

        self.show_dashboard()
        self.reset_inactivity_timer()

    def show_dashboard(self):
        """Display the authenticated dashboard."""

        if self.encryption_key is None:
            self.show_login_screen()
            return

        self.clear_screen()

        header = tk.Frame(
            self.root,
            bg="#1E293B",
            padx=25,
            pady=20
        )

        header.pack(fill="x")

        tk.Label(
            header,
            text="Password Manager",
            font=("Segoe UI", 18, "bold"),
            bg="#1E293B",
            fg="#FFFFFF"
        ).pack(side="left")

        ttk.Button(
            header,
            text="Logout",
            command=self.logout
        ).pack(side="right")

        content = tk.Frame(
            self.root,
            bg="#F1F5F9",
            padx=30,
            pady=30
        )

        content.pack(fill="both", expand=True)

        tk.Label(
            content,
            text="My Passwords",
            font=("Segoe UI", 22, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        ).pack(anchor="w")

        tk.Label(
            content,
            text="Vault unlocked successfully.",
            font=("Segoe UI", 11),
            bg="#F1F5F9",
            fg="#15803D"
        ).pack(anchor="w", pady=10)

                # Password search bar
        search_frame = tk.Frame(content, bg="#F1F5F9")
        search_frame.pack(fill="x", pady=(5, 10))

        tk.Label(
            search_frame,
            text="Search:",
            font=("Segoe UI", 11),
            bg="#F1F5F9"
        ).pack(side="left", padx=(0, 10))

        self.search_var = tk.StringVar()

        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Segoe UI", 11)
        )
        search_entry.pack(side="left", fill="x", expand=True)

        ttk.Button(
            search_frame,
            text="Clear",
            command=lambda: self.search_var.set("")
        ).pack(side="left", padx=(10, 0))

        columns = ("website", "username", "password")

        self.password_table = ttk.Treeview(
            content,
            columns=columns,
            show="headings"
        )

        self.password_table.heading("website", text="Website")
        self.password_table.heading("username", text="Username")
        self.password_table.heading("password", text="Password")

        self.password_table.pack(
            fill="both",
            expand=True,
            pady=15
        )

        buttons = tk.Frame(content, bg="#F1F5F9")
        buttons.pack(fill="x")
        buttons = tk.Frame(content, bg="#F1F5F9")
        buttons.pack(fill="x")

        ttk.Button(
            buttons,
            text="Add",
            command=self.add_password
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="View",
            command=self.view_password
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Edit",
            command=self.edit_password
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            buttons,
            text="Delete",
            command=self.delete_password
        ).pack(side="left", padx=(0, 10))

        self.search_var.trace_add(
                    "write",
                    lambda *_: self.refresh_passwords()
                )

        self.refresh_passwords()

    
    def refresh_passwords(self):
        """Refresh the password table."""

        if self.encryption_key is None:
            return

        search_query = self.search_var.get().strip().casefold()

        for item in self.password_table.get_children():
            self.password_table.delete(item)

        for record in database.get_passwords():
            record_id, website, username, encrypted = record

            if search_query:
                if (
                    search_query not in website.casefold()
                    and search_query not in username.casefold()
                ):
                    continue

            self.password_table.insert(
                "",
                "end",
                iid=str(record_id),
                values=(website, username, "********")
            )

    def get_selected_record(self):
        """Retrieve the selected password record."""

        if self.encryption_key is None:
            return None

        selected = self.password_table.selection()

        if len(selected) != 1:
            messagebox.showwarning(
                "Selection Required",
                "Please select one password."
            )
            return None

        return database.get_password(int(selected[0]))

    def add_password(self):
        """Add a new encrypted password."""

        if self.encryption_key is None:
            return

        session_key = self.encryption_key

        website = simpledialog.askstring(
            "Add Password",
            "Enter website:",
            parent=self.root
        )

        if self.encryption_key is not session_key:
            return

        if not website or not website.strip():
            return

        username = simpledialog.askstring(
            "Add Password",
            "Enter username:",
            parent=self.root
        )

        if self.encryption_key is not session_key:
            return

        if not username or not username.strip():
            return

        password = simpledialog.askstring(
            "Add Password",
            "Enter password:",
            show="*",
            parent=self.root
        )

        if self.encryption_key is not session_key:
            return

        if not password:
            return

        encrypted = encrypt_password(
            password,
            self.encryption_key
        )

        database.add_password(
            website.strip(),
            username.strip(),
            encrypted
        )

        self.refresh_passwords()

        messagebox.showinfo(
            "Success",
            "Password saved successfully."
        )

    def view_password(self):
        """Decrypt and display the selected password."""

        record = self.get_selected_record()

        if record is None:
            return

        try:
            password = decrypt_password(
                record[3],
                self.encryption_key
            )

            details_window = tk.Toplevel(self.root)
            details_window.title("Password Details")
            details_window.geometry("450x250")
            details_window.resizable(False, False)
            details_window.configure(bg="#F1F5F9")
            details_window.transient(self.root)

            tk.Label(
                details_window,
                text="Password Details",
                font=("Segoe UI", 16, "bold"),
                bg="#F1F5F9"
            ).pack(pady=15)

            tk.Label(
                details_window,
                text=f"Website: {record[1]}\n"
                     f"Username: {record[2]}\n"
                     f"Password: {password}",
                font=("Segoe UI", 11),
                bg="#F1F5F9",
                justify="left"
            ).pack(pady=15)

            ttk.Button(
                details_window,
                text="Close",
                command=details_window.destroy
            ).pack(pady=10)

        except InvalidToken:
            messagebox.showerror(
                "Decryption Error",
                "Unable to decrypt this password."
            )
    def edit_password(self):
        """Update an existing password record."""

        record = self.get_selected_record()

        if record is None or self.encryption_key is None:
            return

        session_key = self.encryption_key

        website = simpledialog.askstring(
            "Edit Password",
            "Enter website:",
            initialvalue=record[1],
            parent=self.root
        )

        if self.encryption_key is not session_key:
            return

        if not website or not website.strip():
            return

        username = simpledialog.askstring(
            "Edit Password",
            "Enter username:",
            initialvalue=record[2],
            parent=self.root
        )

        if self.encryption_key is not session_key:
            return

        if not username or not username.strip():
            return

        password = simpledialog.askstring(
            "Edit Password",
            "Enter new password (leave blank to keep current):",
            show="*",
            parent=self.root
        )

        if self.encryption_key is not session_key:
            return

        if password is None:
            return

        encrypted = record[3]

        if password:
            encrypted = encrypt_password(
                password,
                self.encryption_key
            )

        updated = database.update_password(
            record[0],
            website.strip(),
            username.strip(),
            encrypted
        )

        self.refresh_passwords()

        if updated:
            messagebox.showinfo(
                "Success",
                "Password updated successfully."
            )
        else:
            messagebox.showerror(
                "Error",
                "Password record not found."
            )
    def delete_password(self):
        """Delete the selected password record."""

        record = self.get_selected_record()

        if record is None or self.encryption_key is None:
            return

        session_key = self.encryption_key

        confirmed = messagebox.askyesno(
            "Confirm Deletion",
            f"Delete the password for {record[1]}?",
            parent=self.root
        )

        if self.encryption_key is not session_key:
            return

        if not confirmed:
            return

        deleted = database.delete_password(record[0])

        self.refresh_passwords()

        if deleted:
            messagebox.showinfo(
                "Success",
                "Password deleted successfully."
            )
        else:
            messagebox.showerror(
                "Error",
                "Password record not found."
            )

    def cancel_inactivity_timer(self):
        """Cancel the current inactivity timer."""

        if self.inactivity_timer is not None:
            self.root.after_cancel(self.inactivity_timer)
            self.inactivity_timer = None

    def reset_inactivity_timer(self, event=None):
        """Restart the timer when the user interacts."""

        self.cancel_inactivity_timer()

        if self.encryption_key is not None:
            self.inactivity_timer = self.root.after(
                self.inactivity_timeout,
                self.auto_lock
            )

    def auto_lock(self):
        """Automatically lock the vault after inactivity."""

        self.inactivity_timer = None
        self.logout()

    def close_dialog_windows(self):
        """Close application dialog windows."""

        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Toplevel):
                widget.destroy()

    def logout(self):
        """End the current session."""

        self.cancel_inactivity_timer()
        self.encryption_key = None
        self.close_dialog_windows()
        self.show_login_screen()

    def close_app(self):
        """Safely close the application."""

        self.cancel_inactivity_timer()
        self.encryption_key = None
        self.root.destroy()


def main():
    root = tk.Tk()
    app = PasswordManagerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
