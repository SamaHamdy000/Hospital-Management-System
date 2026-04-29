"""
main.py — Hospital Management System
Entry point: assembles sidebar + all tabs.

Run:
    python main.py
"""

import tkinter as tk
from login import LoginWindow
from widgets import COLORS, FONT_BOLD, FONT_LABEL
from dashboard_tab import DashboardTab
from patients_tab import PatientsTab
from appointments_tab import AppointmentsTab


# ── Navigation Configuration ────────────────────────────────────────────────
NAV_ITEMS = [
    ("🏠  Dashboard", "dashboard"),
    ("👥  Patients", "patients"),
    ("📅  Appointments", "appointments"),
]


class HospitalApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🏥  Hospital Management System")
        self.geometry("1150x740")
        self.minsize(900, 580)
        self.configure(bg=COLORS["bg"])

        self._build_layout()
        self._show_tab("dashboard")

    # ── Layout ──────────────────────────────────────────────────────────────

    def _build_layout(self):
        # ── Sidebar ──
        sidebar = tk.Frame(self, bg=COLORS["sidebar"], width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo
        logo_frame = tk.Frame(sidebar, bg=COLORS["sidebar"])
        logo_frame.pack(fill="x", pady=(20, 12))

        tk.Label(
            logo_frame,
            text="🏥",
            font=("Arial", 38),
            bg=COLORS["sidebar"],
            fg=COLORS["white"]
        ).pack()

        tk.Label(
            logo_frame,
            text="MediCare",
            font=("Cairo", 17, "bold"),
            bg=COLORS["sidebar"],
            fg="#4fc3f7"
        ).pack()

        tk.Label(
            logo_frame,
            text="Hospital System",
            font=("Cairo", 10),
            bg=COLORS["sidebar"],
            fg="#7f8c8d"
        ).pack()

        tk.Frame(sidebar, bg="#3d5166", height=1).pack(
            fill="x", padx=16, pady=8
        )

        # Navigation buttons
        self._nav_btns: dict[str, tk.Button] = {}

        for label, key in NAV_ITEMS:
            btn = tk.Button(
                sidebar,
                text=label,
                font=FONT_BOLD,
                anchor="w",
                bg=COLORS["sidebar"],
                fg=COLORS["white"],
                activebackground=COLORS["sidebar_hl"],
                activeforeground=COLORS["white"],
                relief="flat",
                cursor="hand2",
                padx=16,
                pady=10,
                command=lambda k=key: self._show_tab(k)
            )
            btn.pack(fill="x", padx=8, pady=2)
            self._nav_btns[key] = btn

        # Footer
        tk.Frame(
            sidebar,
            bg="#3d5166",
            height=1
        ).pack(fill="x", padx=16, pady=8, side="bottom")

        tk.Label(
            sidebar,
            text="© 2025 MediCare",
            font=("Cairo", 9),
            bg=COLORS["sidebar"],
            fg="#7f8c8d"
        ).pack(side="bottom", pady=8)

        # ── Main Content ──
        self._content = tk.Frame(self, bg=COLORS["bg"])
        self._content.pack(side="left", fill="both", expand=True)

        # Build all tab frames (hidden until selected)
        self._tabs: dict[str, tk.Frame] = {
            "dashboard": DashboardTab(self._content),
            "patients": PatientsTab(self._content),
            "appointments": AppointmentsTab(self._content),
        }

        self._current: str | None = None

    # ── Navigation ──────────────────────────────────────────────────────────

    def _show_tab(self, key: str):
        if self._current:
            self._tabs[self._current].pack_forget()
            self._nav_btns[self._current].configure(
                bg=COLORS["sidebar"]
            )

        self._current = key
        self._tabs[key].pack(fill="both", expand=True)
        self._nav_btns[key].configure(
            bg=COLORS["sidebar_hl"]
        )

        if key == "dashboard":
            self._tabs["dashboard"].refresh()


# ── Entry Point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    LoginWindow().mainloop()