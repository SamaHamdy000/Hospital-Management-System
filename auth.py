import sqlite3

class AuthStore:
    def __init__(self):
        self.conn = sqlite3.connect("users.db")
        self.cursor = self.conn.cursor()
        self._create_table()
        self._seed_admin()

    def _create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT
            )
        """)
        self.conn.commit()

    def _seed_admin(self):
        self.cursor.execute("SELECT * FROM users WHERE username=?", ("admin",))
        if not self.cursor.fetchone():
            self.cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                ("admin", "1234")
            )
            self.conn.commit()

    # ── SIGN UP ─────────────────────────────
    def sign_up(self, username, password):
        if not username or not password:
            return False, "Username and password are required"

        try:
            self.cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            self.conn.commit()
            return True, "Account created successfully"
        except sqlite3.IntegrityError:
            return False, "Username already exists"

    # ── SIGN IN ─────────────────────────────
    def sign_in(self, username, password):
        self.cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = self.cursor.fetchone()

        if user:
            return True, "Login successful"
        return False, "Invalid username or password"


auth_store = AuthStore()