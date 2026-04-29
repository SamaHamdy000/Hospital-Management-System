import tkinter as tk
from tkinter import messagebox
from models  import appt_store, STATUSES
from widgets import (
    COLORS, FONT_TITLE, FONT_LABEL, FONT_BOLD, FONT_SMALL,
    card, action_button, LabeledEntry, StyledTable,
)

STATUS_COLORS = {
    "scheduled":  "#2980b9",
    "completed":  "#27ae60",
    "cancelled":   "#e74c3c",
}


class AppointmentsTab(tk.Frame):

    def __init__(self, master, **kwargs):
        super().__init__(master, bg=COLORS["bg"], **kwargs)
        self._selected_id: int | None = None
        self._build_ui()
        self._load_table()

    # ── Layout ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header ──
        hdr = tk.Frame(self, bg=COLORS["bg"])
        hdr.pack(fill="x", padx=20, pady=(18, 6))

        tk.Label(hdr, text="📅  Appointment management", font=FONT_TITLE,
                    bg=COLORS["bg"], fg=COLORS["text"]).pack(side="left")

        # Search
        sf = tk.Frame(hdr, bg=COLORS["bg"])
        sf.pack(side="right")
        tk.Label(sf, text="🔍", font=("Arial", 14),
                    bg=COLORS["bg"]).pack(side="left")
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._load_table())
        tk.Entry(sf, textvariable=self._search_var, font=FONT_LABEL,
                    width=26, relief="solid", bd=1,
                    bg=COLORS["white"]).pack(side="left", padx=6)

        # ── Stats bar ──
        stats_bar = tk.Frame(self, bg=COLORS["bg"])
        stats_bar.pack(fill="x", padx=20, pady=(0, 8))

        self._stat_labels: dict[str, tk.Label] = {}
        stat_defs = [
            ("total",     "Total appointments", COLORS["accent"]),
            ("scheduled", "scheduled",           COLORS["warning"]),
            ("completed", "completed",           COLORS["success"]),
            ("cancelled", "cancelled",            COLORS["danger"]),
            ("today",     "today",           COLORS["purple"]),
        ]
        for key, title, color in stat_defs:
            pill = tk.Frame(stats_bar, bg=color, bd=0)
            pill.pack(side="left", padx=5, ipady=5, ipadx=10)
            lbl = tk.Label(pill, text="0", font=FONT_BOLD,
                        bg=color, fg=COLORS["white"])
            lbl.pack()
            tk.Label(pill, text=title, font=FONT_SMALL,
                        bg=color, fg="#ccddee").pack()
            self._stat_labels[key] = lbl

        # ── Table ──
        tbl_card = card(self)
        tbl_card.pack(fill="both", expand=True, padx=20, pady=4)

        cols = [
            ("#",          45),
            ("Patient",    160),
            ("Doctor",    160),
            ("Date",   105),
            ("time",      75),
            ("Status",    100),
            ("Notes",   220),
        ]
        self._table = StyledTable(tbl_card, cols, on_select=self._on_select)

        # Tag colours per status
        for status, color in STATUS_COLORS.items():
            self._table.tree.tag_configure(status, foreground=color)

        # ── Form card ──
        form_card = card(self)
        form_card.pack(fill="x", padx=20, pady=(4, 16))

        tk.Label(form_card, text="Appointment Details", font=FONT_BOLD,
                    bg=COLORS["card"], fg=COLORS["accent"]).grid(
            row=0, column=0, columnspan=6, sticky="w", padx=12, pady=(10, 2))

        for i in range(6):
            form_card.columnconfigure(i, weight=1)

        self._f_patient = LabeledEntry(form_card, " Patient Name",  row=1, col=0, width=18)
        self._f_doctor  = LabeledEntry(form_card, " Doctor Name",  row=1, col=1, width=18)
        self._f_date    = LabeledEntry(form_card, " Date(YYYY-MM-DD)", row=1, col=2, width=15)
        self._f_time    = LabeledEntry(form_card, " Time (HH:MM)",       row=1, col=3, width=12)
        self._f_status  = LabeledEntry(form_card,"Status",     row=1, col=4, width=10,
                                        options=STATUSES)
        self._f_notes   = LabeledEntry(form_card, "Notes",    row=1, col=5, width=18)

        # Set sensible defaults
        self._f_date.set("2025-05-15")
        self._f_time.set("09:00")

        # ── Buttons ──
        btn_row = tk.Frame(form_card, bg=COLORS["card"])
        btn_row.grid(row=6, column=0, columnspan=6, pady=(4, 12), padx=8)

        for text, color, cmd in [
            ("➕  Add",  COLORS["success"], self._add),
            ("✏️  Edit",  COLORS["accent"],  self._update),
            ("🗑️  Delete",   COLORS["danger"],   self._delete),
            ("🔄  Clear",   COLORS["muted"],    self._clear_form),
        ]:
            action_button(btn_row, text, color, cmd, width=14).pack(
                side="left", padx=6)

    # ── Data ────────────────────────────────────────────────────────────────

    def _load_table(self, *_):
        q = self._search_var.get().strip()
        appts = appt_store.search(q) if q else appt_store.get_all()

        self._table.tree.delete(*self._table.tree.get_children())
        for i, a in enumerate(appts):
            tag = a.status if a.status in STATUS_COLORS else ("odd" if i % 2 else "even")
            self._table.tree.insert(
                "", "end", iid=str(a.id), tags=(tag,),
                values=(a.id, a.patient_name, a.doctor_name,
                        a.date, a.time, a.status, a.notes),
            )

        # Update stats pills
        s = appt_store.stats()
        for key, lbl in self._stat_labels.items():
            lbl.configure(text=str(s.get(key, 0)))

    def _on_select(self, _=None):
        aid = self._table.selected_id()
        if aid is None:
            return
        a = appt_store.get_by_id(aid)
        if not a:
            return
        self._selected_id = aid
        self._f_patient.set(a.patient_name)
        self._f_doctor.set(a.doctor_name)
        self._f_date.set(a.date)
        self._f_time.set(a.time)
        self._f_status.set(a.status)
        self._f_notes.set(a.notes)

    # ── CRUD ────────────────────────────────────────────────────────────────

    def _get_form(self):
        return (
            self._f_patient.get(),
            self._f_doctor.get(),
            self._f_date.get(),
            self._f_time.get(),
            self._f_status.get(),
            self._f_notes.get(),
        )

    def _validate(self, patient, doctor, date, time):
        if not patient:
            messagebox.showwarning("Warning", "Patient name is required.")
            return False
        if not doctor:
            messagebox.showwarning("Warning", "Doctor name is required.")
            return False
        if not date or len(date) != 10:
            messagebox.showwarning("Warning", "Date must be in YYYY-MM-DD format.")
            return False
        if not time or len(time) != 5:
            messagebox.showwarning("Warning", "Time must be in HH:MM format.")
            return False
        return True

    def _add(self):
        patient, doctor, date, time, status, notes = self._get_form()
        if not self._validate(patient, doctor, date, time):
            return
        appt_store.add(patient, doctor, date, time, status, notes)
        self._clear_form()
        self._load_table()
        messagebox.showinfo("Success", "Appointment added successfully.")

    def _update(self):
        if not self._selected_id:
            messagebox.showwarning("Warning", "Please select an appointment from the table first.")
            return
        patient, doctor, date, time, status, notes = self._get_form()
        if not self._validate(patient, doctor, date, time):
            return
        appt_store.update(
        self._selected_id,
        patient,
        doctor,
        date,
        time,
        status,
        notes
    )
        self._clear_form()
        self._load_table()
        messagebox.showinfo("Success", "Appointment updated successfully.")

    def _delete(self):
        if not self._selected_id:
            messagebox.showwarning("Warning", "Please select an appointment from the table first.")
            return
        a = appt_store.get_by_id(self._selected_id)
        label = f"{a.patient_name} — {a.date}" if a else "?"
        if messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete this appointment?\n{label}"
        ):
            appt_store.delete(self._selected_id)
            self._clear_form()
            self._load_table()

    def _clear_form(self):
        self._selected_id = None
        self._f_patient.clear()
        self._f_doctor.clear()
        self._f_date.set("2025-05-15")
        self._f_time.set("09:00")
        self._f_status.set(STATUSES[0])
        self._f_notes.clear()
        self._table.tree.selection_remove(self._table.tree.selection())
