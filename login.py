import tkinter as tk
from auth import auth_store


# ── Popup ─────────────────────────────
def show_popup(parent, kind, title, message, on_close=None):
    popup = tk.Toplevel(parent)
    popup.title("")
    popup.resizable(False, False)
    popup.grab_set()

    win_w, win_h = 340, 180
    popup.geometry(f"{win_w}x{win_h}")
    popup.configure(bg="#1a1a2e")

    parent.update_idletasks()
    px = parent.winfo_x() + (parent.winfo_width() - win_w) // 2
    py = parent.winfo_y() + (parent.winfo_height() - win_h) // 2
    popup.geometry(f"+{px}+{py}")

    accent = "#4ecca3" if kind == "success" else "#e05c5c"

    tk.Frame(popup, bg=accent, height=4).pack(fill="x")

    header = tk.Frame(popup, bg="#1a1a2e")
    header.pack(pady=(18, 4))

    icon = "✓" if kind == "success" else "✕"
    tk.Label(header, text=icon, font=("Segoe UI", 20, "bold"),
             fg=accent, bg="#1a1a2e").pack(side="left", padx=(0, 8))

    tk.Label(header, text=title, font=("Segoe UI", 13, "bold"),
             fg="#ffffff", bg="#1a1a2e").pack(side="left")

    tk.Label(popup, text=message, font=("Segoe UI", 10),
             fg="#a0aec0", bg="#1a1a2e", wraplength=280).pack(pady=(2, 16))

    def close():
        popup.destroy()
        if on_close:
            on_close()

    tk.Button(
        popup,
        text="OK",
        font=("Segoe UI", 10, "bold"),
        bg=accent,
        fg="#1a1a2e",
        relief="flat",
        cursor="hand2",
        command=close
    ).pack()

    popup.bind("<Return>", lambda e: close())
    popup.focus_set()


class SignUpWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("Create Account")
        self.resizable(False, False)
        self.configure(bg="#1a1a2e")
        self.grab_set()
        self._build_ui()

        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        px = parent.winfo_x() + (parent.winfo_width() - w) // 2
        py = parent.winfo_y() + (parent.winfo_height() - h) // 2
        self.geometry(f"+{px}+{py}")

    def go_back(self):
        self.destroy()
        self.parent.deiconify()

    def _build_ui(self):
        outer = tk.Frame(self, bg="#1a1a2e", padx=30, pady=30)
        outer.pack(fill="both", expand=True)

        card = tk.Frame(outer, bg="#16213e", padx=30, pady=30)
        card.pack(fill="both", expand=True)

        tk.Label(card, text="✦", font=("Segoe UI", 30),
                 fg="#4ecca3", bg="#16213e").pack()
        tk.Label(card, text="Create Account", font=("Segoe UI", 20, "bold"),
                 fg="#ffffff", bg="#16213e").pack(pady=(4, 2))
        tk.Label(card, text="Join us — it only takes a second",
                 font=("Segoe UI", 9), fg="#718096", bg="#16213e").pack(pady=(0, 20))

        tk.Label(card, text="USERNAME", font=("Segoe UI", 8, "bold"),
                 fg="#4ecca3", bg="#16213e", anchor="w").pack(fill="x")
        self.username = tk.Entry(card, **entry_style())
        self.username.pack(fill="x", ipady=8, pady=(3, 12))

        tk.Label(card, text="PASSWORD", font=("Segoe UI", 8, "bold"),
                 fg="#4ecca3", bg="#16213e", anchor="w").pack(fill="x")
        self.password = tk.Entry(card, show="•", **entry_style())
        self.password.pack(fill="x", ipady=8, pady=(3, 12))

        tk.Label(card, text="CONFIRM PASSWORD", font=("Segoe UI", 8, "bold"),
                 fg="#4ecca3", bg="#16213e", anchor="w").pack(fill="x")
        self.confirm = tk.Entry(card, show="•", **entry_style())
        self.confirm.pack(fill="x", ipady=8, pady=(3, 20))

        tk.Button(card, text="Create Account →",
                  font=("Segoe UI", 11, "bold"),
                  bg="#4ecca3", fg="#1a1a2e",
                  activebackground="#38b28a", activeforeground="#1a1a2e",
                  relief="flat", cursor="hand2",
                  command=self.sign_up).pack(fill="x", pady=(0, 16))

        self.bind("<Return>", lambda e: self.sign_up())

        back_link = tk.Label(card, text="← Back to Sign In",
                             font=("Segoe UI", 9, "bold"),
                             fg="#4ecca3", bg="#16213e", cursor="hand2")
        back_link.pack()
        back_link.bind("<Button-1>", lambda e: self.go_back())

    def sign_up(self):
        user = self.username.get().strip()
        pwd = self.password.get()
        conf = self.confirm.get()

        if not user or not pwd or not conf:
            show_popup(self, "error", "Missing Fields", "Please fill in all fields.")
            return

        if pwd != conf:
            show_popup(self, "error", "Password Mismatch", "Passwords do not match.")
            return

        if len(pwd) < 4:
            show_popup(self, "error", "Weak Password", "Password must be at least 4 characters.")
            return

        ok, msg = auth_store.sign_up(user, pwd)

        if ok:
            show_popup(self, "success", "Account Created!", msg, on_close=self.go_back)
        else:
            show_popup(self, "error", "Sign Up Failed", msg)


# ── Entry style ─────────────────────────────
def entry_style():
    return dict(
        font=("Segoe UI", 11),
        bg="#16213e",
        fg="#e2e8f0",
        insertbackground="#4ecca3",
        relief="flat",
        highlightthickness=1,
        highlightcolor="#4ecca3",
        highlightbackground="#2d3748",
    )


# ── LOGIN ─────────────────────────────
class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Welcome Back")
        self.geometry("420x520")
        self.resizable(False, False)
        self.configure(bg="#1a1a2e")

        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"420x520+{(sw-420)//2}+{(sh-520)//2}")

        self._build_ui()

    def _build_ui(self):
        card = tk.Frame(self, bg="#16213e", padx=36, pady=36)
        card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=440)

        tk.Label(card, text="Sign In",
                 font=("Segoe UI", 20, "bold"),
                 fg="#ffffff", bg="#16213e").pack(pady=(10, 20))

        tk.Label(card, text="USERNAME", fg="#4ecca3",
                 bg="#16213e").pack(fill="x")
        self.username = tk.Entry(card, **entry_style())
        self.username.pack(fill="x", ipady=8, pady=(3, 14))

        tk.Label(card, text="PASSWORD", fg="#4ecca3",
                 bg="#16213e").pack(fill="x")
        self.password = tk.Entry(card, show="•", **entry_style())
        self.password.pack(fill="x", ipady=8, pady=(3, 20))

        tk.Button(
            card,
            text="Sign In →",
            bg="#4ecca3",
            fg="#1a1a2e",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
            command=self.sign_in
        ).pack(fill="x", pady=(10, 15))

        tk.Button(
            card,
            text="Sign Up",
            fg="#4ecca3",
            bg="#16213e",
            relief="flat",
            cursor="hand2",
            command=self.open_signup
        ).pack()

    def open_signup(self):
        self.withdraw()
        SignUpWindow(self)

    def open_app(self):
        from main import HospitalApp
        self.destroy()
        app = HospitalApp()
        app.mainloop()

    def sign_in(self):
        user = self.username.get().strip()
        pwd = self.password.get()

        if not user or not pwd:
            show_popup(self, "error", "Missing Fields", "Enter both fields.")
            return

        ok, msg = auth_store.sign_in(user, pwd)

        if ok:
            show_popup(self, "success", "Login Successful", msg, on_close=self.open_app)
        else:
            show_popup(self, "error", "Failed", msg)


if __name__ == "__main__":
    LoginWindow().mainloop()