"""
patients_tab.py — Hospital Management System
Full CRUD interface for managing patients (Tkinter, in-memory).
"""

import tkinter as tk
from tkinter import messagebox
from models import store
from widgets import (
    COLORS, FONT_TITLE, FONT_LABEL, FONT_BOLD, FONT_BTN,
    card, action_button, LabeledEntry, StyledTable
)

GENDERS = ["Male", "Female"]
BLOOD_TYPES = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]


class PatientsTab(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=COLORS["bg"], **kwargs)
        self._selected_id: int | None = None
        self._build_ui()
        self._load_table()

    # ── Layout ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header row ──
        hdr = tk.Frame(self, bg=COLORS["bg"])
        hdr.pack(fill="x", padx=32, pady=(18, 6))

        tk.Label(
            hdr,
            text="👥  Patient Management",
            font=FONT_TITLE,
            bg=COLORS["bg"],
            fg=COLORS["text"]
        ).pack(side="left")

        # Search
        search_frame = tk.Frame(hdr, bg=COLORS["bg"])
        search_frame.pack(side="right")

        tk.Label(
            search_frame,
            text="🔍",
            font=("Arial", 14),
            bg=COLORS["bg"]
        ).pack(side="left")

        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._load_table())

        tk.Entry(
            search_frame,
            textvariable=self._search_var,
            font=FONT_LABEL,
            width=26,
            relief="solid",
            bd=1,
            bg=COLORS["white"]
        ).pack(side="left", padx=6)

        # ── Table ──
        tbl_card = card(self)
        tbl_card.pack(fill="both", expand=True, padx=20, pady=6)

        cols = [
            ("#", 45),
            ("Name", 180),
            ("Age", 60),
            ("Gender", 75),
            ("Phone", 130),
            ("Address", 160),
            ("Blood Type", 95),
            ("Registration Date", 115),
        ]

        self._table = StyledTable(tbl_card, cols, on_select=self._on_select)
        self._table.tree.pack(fill="both", expand=True)

        # ── Form card ──
        form_card = card(self)
        form_card.pack(fill="x", padx=20, pady=(0, 16))

        tk.Label(
            form_card,
            text="Patient Information",
            font=FONT_BOLD,
            bg=COLORS["card"],
            fg=COLORS["accent"]
        ).grid(row=0, column=0, columnspan=6,
               sticky="w", padx=12, pady=(10, 2))

        # Configure columns to expand
        for i in range(6):
            form_card.columnconfigure(i, weight=1)

        self._f_name = LabeledEntry(
            form_card, "Name", row=2, col=0, width=20
        )
        self._f_age = LabeledEntry(
            form_card, "Age", row=2, col=1, width=8
        )
        self._f_phone = LabeledEntry(
            form_card, "Phone", row=2, col=2, width=16
        )
        self._f_addr = LabeledEntry(
            form_card, "Address", row=2, col=3, width=20
        )
        self._f_gen = LabeledEntry(
            form_card, "Gender", row=2, col=4, width=10,
            options=GENDERS
        )
        self._f_bt = LabeledEntry(
            form_card, "Blood Type", row=2, col=5, width=8,
            options=BLOOD_TYPES
        )

        # ── Action buttons ──
        btn_row = tk.Frame(form_card, bg=COLORS["card"])
        btn_row.grid(row=6, column=0, columnspan=6,
                     pady=(4, 12), padx=8)

        for text, color, cmd in [
            ("➕  Add", COLORS["success"], self._add),
            ("✏️  Update", COLORS["accent"], self._update),
            ("🗑️  Delete", COLORS["danger"], self._delete),
            ("🔄  Clear", COLORS["muted"], self._clear_form),
        ]:
            action_button(
                btn_row, text, color, cmd, width=14
            ).pack(side="left", padx=6)

    # ── Data ────────────────────────────────────────────────────────────────

    def _load_table(self, *_):
        q = self._search_var.get().strip()
        patients = store.search(q) if q else store.get_all()

        rows = [
            (
                p.id, p.name, p.age, p.gender,
                p.phone, p.address, p.blood_type, p.created_at
            )
            for p in patients
        ]
        self._table.load(rows)

    def _on_select(self, _=None):
        pid = self._table.selected_id()
        if pid is None:
            return

        p = store.get_by_id(pid)
        if not p:
            return

        self._selected_id = pid
        self._f_name.set(p.name)
        self._f_age.set(str(p.age))
        self._f_phone.set(p.phone)
        self._f_addr.set(p.address)
        self._f_gen.set(p.gender)
        self._f_bt.set(p.blood_type)

    # ── CRUD ────────────────────────────────────────────────────────────────

    def _get_form(self):
        return (
            self._f_name.get(),
            self._f_age.get(),
            self._f_gen.get(),
            self._f_phone.get(),
            self._f_addr.get(),
            self._f_bt.get()
        )

    def _add(self):
        name, age, gender, phone, addr, bt = self._get_form()

        if not name:
            messagebox.showwarning("Warning", "Patient name is required.")
            return

        store.add(name, age, gender, phone, addr, bt)
        self._clear_form()
        self._load_table()
        messagebox.showinfo("Success", "Patient added successfully.")

    def _update(self):
        if not self._selected_id:
            messagebox.showwarning(
                "Warning",
                "Please select a patient from the table first."
            )
            return

        name, age, gender, phone, addr, bt = self._get_form()

        if not name:
            messagebox.showwarning("Warning", "Patient name is required.")
            return

        store.update(
            self._selected_id,
            name, age, gender, phone, addr, bt
        )
        self._clear_form()
        self._load_table()
        messagebox.showinfo(
            "Success",
            "Patient information updated successfully."
        )

    def _delete(self):
        if not self._selected_id:
            messagebox.showwarning(
                "Warning",
                "Please select a patient from the table first."
            )
            return

        p = store.get_by_id(self._selected_id)
        name = p.name if p else "Unknown"

        if messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete patient: {name}?"
        ):
            store.delete(self._selected_id)
            self._clear_form()
            self._load_table()

    def _clear_form(self):
        self._selected_id = None

        for f in (
            self._f_name,
            self._f_age,
            self._f_phone,
            self._f_addr
        ):
            f.clear()

        self._f_gen.set(GENDERS[0])
        self._f_bt.set(BLOOD_TYPES[0])

        # Deselect table row
        self._table.tree.selection_remove(
            self._table.tree.selection()
        )