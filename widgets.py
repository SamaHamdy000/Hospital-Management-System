

import tkinter as tk
from tkinter import ttk
from typing import Callable


# ── Colour palette ─────────────────────────────────────────────────────────
COLORS = {
    "bg":        "#f5f6fa",
    "sidebar":   "#2c3e50",
    "sidebar_hl":"#1a252f",
    "accent":    "#2980b9",
    "success":   "#27ae60",
    "danger":    "#e74c3c",
    "warning":   "#e67e22",
    "purple":    "#8e44ad",
    "text":      "#2c3e50",
    "muted":     "#7f8c8d",
    "white":     "#ffffff",
    "card":      "#ffffff",
    "border":    "#dfe6e9",
    "row_odd":   "#f8f9fa",
    "row_even":  "#ffffff",
}

FONT_TITLE  = ("Cairo", 20, "bold")
FONT_LABEL  = ("Cairo", 12)
FONT_BOLD   = ("Cairo", 12, "bold")
FONT_SMALL  = ("Cairo", 10)
FONT_BTN    = ("Cairo", 12, "bold")


# ── Helpers ─────────────────────────────────────────────────────────────────

def section_label(parent, text: str) -> tk.Label:
    lbl = tk.Label(parent, text=text, font=FONT_TITLE,
                   bg=COLORS["bg"], fg=COLORS["text"])
    return lbl


def card(parent, **kwargs) -> tk.Frame:
    f = tk.Frame(parent, bg=COLORS["card"],
                 relief="flat", bd=1,
                 highlightbackground=COLORS["border"],
                 highlightthickness=1,
                 **kwargs)
    return f


def action_button(parent, text: str, color: str,
                  command: Callable, width: int = 14) -> tk.Button:
    btn = tk.Button(
        parent, text=text, font=FONT_BTN,
        bg=color, fg=COLORS["white"],
        activebackground=color, activeforeground=COLORS["white"],
        relief="flat", cursor="hand2",
        padx=10, pady=6, width=width,
        command=command,
    )
    # Hover effect
    btn.bind("<Enter>", lambda e: btn.configure(bg=_darken(color)))
    btn.bind("<Leave>", lambda e: btn.configure(bg=color))
    return btn


def _darken(hex_color: str, factor: float = 0.85) -> str:
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return "#{:02x}{:02x}{:02x}".format(
        int(r * factor), int(g * factor), int(b * factor)
    )


class LabeledEntry:

    def __init__(self, parent, label: str, row: int, col: int = 0,
                 width: int = 22, options: list | None = None):
        tk.Label(parent, text=label, font=FONT_LABEL,
                 bg=COLORS["card"], fg=COLORS["text"]).grid(
            row=row * 2, column=col, sticky="w", padx=8, pady=(8, 0))

        self.var = tk.StringVar()
        if options:
            self.widget = ttk.Combobox(parent, textvariable=self.var,
                                       values=options, state="readonly",
                                       font=FONT_LABEL, width=width)
            self.widget.current(0)
        else:
            self.widget = tk.Entry(parent, textvariable=self.var,
                                   font=FONT_LABEL, width=width + 2,
                                   relief="solid", bd=1,
                                   bg=COLORS["white"], fg=COLORS["text"],
                                   insertbackground=COLORS["text"])
        self.widget.grid(row=row * 2 + 1, column=col, sticky="ew",
                         padx=8, pady=(0, 6))

    def get(self) -> str:
        return self.var.get().strip()

    def set(self, value):
        self.var.set(value)

    def clear(self):
        self.var.set("")


class StyledTable:

    def __init__(self, parent, columns: list[tuple[str, int]],
                 on_select: Callable | None = None):
        container = tk.Frame(parent, bg=COLORS["bg"])
        container.pack(fill="both", expand=True, padx=0, pady=0)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Hospital.Treeview",
                        background=COLORS["white"],
                        fieldbackground=COLORS["white"],
                        foreground=COLORS["text"],
                        font=FONT_LABEL,
                        rowheight=28)
        style.configure("Hospital.Treeview.Heading",
                        background=COLORS["accent"],
                        foreground=COLORS["white"],
                        font=FONT_BOLD,
                        relief="flat")
        style.map("Hospital.Treeview",
                  background=[("selected", COLORS["accent"])],
                  foreground=[("selected", COLORS["white"])])

        col_ids = [f"c{i}" for i in range(len(columns))]
        self.tree = ttk.Treeview(container, columns=col_ids,
                                 show="headings", style="Hospital.Treeview")

        for cid, (heading, width) in zip(col_ids, columns):
            self.tree.heading(cid, text=heading)
            self.tree.column(cid, width=width, anchor="center", minwidth=40)

        self.tree.tag_configure("odd",  background=COLORS["row_odd"])
        self.tree.tag_configure("even", background=COLORS["row_even"])

        vsb = ttk.Scrollbar(container, orient="vertical",
                            command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        if on_select:
            self.tree.bind("<<TreeviewSelect>>", on_select)

    def load(self, rows: list[tuple]):
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            tag = "odd" if i % 2 else "even"
            self.tree.insert("", "end", iid=str(row[0]),
                             values=row, tags=(tag,))

    def selected_id(self) -> int | None:
        sel = self.tree.selection()
        return int(sel[0]) if sel else None
