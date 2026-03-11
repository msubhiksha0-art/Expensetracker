import tkinter as tk
from tkinter import ttk, messagebox, font
import json
import os
from datetime import datetime
from collections import defaultdict

DATA_FILE = "expenses.json"

# ── Load / Save ────────────────────────────────────────────────────────────────

def load_expenses():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []

def save_expenses(expenses):
    with open(DATA_FILE, "w") as f:
        json.dump(expenses, f, indent=2)

# ── Palette & Fonts ────────────────────────────────────────────────────────────

BG        = "#0F0F13"
SURFACE   = "#1A1A24"
CARD      = "#22222F"
BORDER    = "#2E2E3E"
ACCENT    = "#7C6AF7"       # violet
ACCENT2   = "#F7A26A"       # amber
SUCCESS   = "#56C596"
DANGER    = "#F76A7A"
TEXT      = "#EEEEF5"
SUBTEXT   = "#8888AA"

CATEGORIES = ["🍔 Food", "🚗 Travel", "🛍️ Shopping",
               "🎬 Entertainment", "💊 Health", "📚 Education",
               "💡 Utilities", "📦 Others"]

CAT_COLORS = {
    "🍔 Food":          "#F7A26A",
    "🚗 Travel":        "#7C6AF7",
    "🛍️ Shopping":     "#F76A7A",
    "🎬 Entertainment": "#56C596",
    "💊 Health":        "#6AF7E4",
    "📚 Education":     "#F7E26A",
    "💡 Utilities":     "#C56AF7",
    "📦 Others":        "#8888AA",
}

# ── Main Application ───────────────────────────────────────────────────────────

class ExpenseTracker(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Expense Tracker")
        self.geometry("860x700")
        self.minsize(780, 620)
        self.configure(bg=BG)
        self.expenses = load_expenses()
        self._build_fonts()
        self._build_ui()
        self._refresh_table()
        self._refresh_summary()

    # ── Fonts ──────────────────────────────────────────────────────────────────

    def _build_fonts(self):
        self.f_title  = font.Font(family="Segoe UI", size=20, weight="bold")
        self.f_head   = font.Font(family="Segoe UI", size=11, weight="bold")
        self.f_body   = font.Font(family="Segoe UI", size=10)
        self.f_small  = font.Font(family="Segoe UI", size=9)
        self.f_big    = font.Font(family="Segoe UI", size=26, weight="bold")
        self.f_label  = font.Font(family="Segoe UI", size=10, weight="bold")

    # ── Root UI ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header ─────────────────────────────────────────────────────────────
        header = tk.Frame(self, bg=SURFACE, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="💰  Expense Tracker",
                 font=self.f_title, bg=SURFACE, fg=TEXT).pack(side="left", padx=24)
        self.lbl_date = tk.Label(header, text=datetime.now().strftime("%A, %d %b %Y"),
                                 font=self.f_small, bg=SURFACE, fg=SUBTEXT)
        self.lbl_date.pack(side="right", padx=24)

        # ── Two-column body ────────────────────────────────────────────────────
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=12)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        self._build_left(body)
        self._build_right(body)

    # ── Left Panel ─────────────────────────────────────────────────────────────

    def _build_left(self, parent):
        left = tk.Frame(parent, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        # Add expense card
        card = self._card(left, "Add Expense")
        card.pack(fill="x", pady=(0, 12))

        self._field(card, "Amount (₹)", "amount")
        self._field(card, "Note (optional)", "note")
        self._dropdown(card)
        self._datefield(card)

        btn = tk.Button(card, text="+ Add Expense", font=self.f_head,
                        bg=ACCENT, fg="white", relief="flat",
                        activebackground="#6355D4", activeforeground="white",
                        cursor="hand2", pady=10,
                        command=self._add_expense)
        btn.pack(fill="x", padx=16, pady=(8, 16))

        # Summary card
        sum_card = self._card(left, "Summary")
        sum_card.pack(fill="x")

        self.lbl_total = tk.Label(sum_card, text="₹0", font=self.f_big,
                                  bg=CARD, fg=ACCENT)
        self.lbl_total.pack(pady=(4, 0))
        tk.Label(sum_card, text="Total Spent", font=self.f_small,
                 bg=CARD, fg=SUBTEXT).pack()

        self.cat_frame = tk.Frame(sum_card, bg=CARD)
        self.cat_frame.pack(fill="x", padx=16, pady=12)

    def _card(self, parent, title):
        frame = tk.Frame(parent, bg=CARD, bd=0,
                         highlightthickness=1, highlightbackground=BORDER)
        tk.Label(frame, text=title, font=self.f_head,
                 bg=CARD, fg=TEXT).pack(anchor="w", padx=16, pady=(12, 6))
        sep = tk.Frame(frame, bg=BORDER, height=1)
        sep.pack(fill="x", padx=16, pady=(0, 8))
        return frame

    def _field(self, parent, label, attr):
        tk.Label(parent, text=label, font=self.f_label,
                 bg=CARD, fg=SUBTEXT).pack(anchor="w", padx=16, pady=(4, 2))
        var = tk.StringVar()
        entry = tk.Entry(parent, textvariable=var, font=self.f_body,
                         bg=SURFACE, fg=TEXT, insertbackground=TEXT,
                         relief="flat", bd=0,
                         highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=ACCENT)
        entry.pack(fill="x", padx=16, ipady=8)
        setattr(self, f"var_{attr}", var)

    def _dropdown(self, parent):
        tk.Label(parent, text="Category", font=self.f_label,
                 bg=CARD, fg=SUBTEXT).pack(anchor="w", padx=16, pady=(8, 2))
        self.var_cat = tk.StringVar(value=CATEGORIES[0])
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.TCombobox",
                         fieldbackground=SURFACE,
                         background=SURFACE,
                         foreground=TEXT,
                         selectbackground=ACCENT,
                         selectforeground=TEXT,
                         bordercolor=BORDER,
                         arrowcolor=SUBTEXT)
        cb = ttk.Combobox(parent, textvariable=self.var_cat,
                          values=CATEGORIES, state="readonly",
                          font=self.f_body, style="Dark.TCombobox")
        cb.pack(fill="x", padx=16, ipady=6)

    def _datefield(self, parent):
        tk.Label(parent, text="Date", font=self.f_label,
                 bg=CARD, fg=SUBTEXT).pack(anchor="w", padx=16, pady=(8, 2))
        self.var_date = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y"))
        entry = tk.Entry(parent, textvariable=self.var_date, font=self.f_body,
                         bg=SURFACE, fg=TEXT, insertbackground=TEXT,
                         relief="flat", bd=0,
                         highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=ACCENT)
        entry.pack(fill="x", padx=16, ipady=8)

    # ── Right Panel ────────────────────────────────────────────────────────────

    def _build_right(self, parent):
        right = tk.Frame(parent, bg=CARD, bd=0,
                         highlightthickness=1, highlightbackground=BORDER)
        right.grid(row=0, column=1, sticky="nsew")

        # Header row
        top = tk.Frame(right, bg=CARD)
        top.pack(fill="x", padx=16, pady=(12, 6))
        tk.Label(top, text="Expense History", font=self.f_head,
                 bg=CARD, fg=TEXT).pack(side="left")
        tk.Button(top, text="🗑 Clear All", font=self.f_small,
                  bg=SURFACE, fg=DANGER, relief="flat",
                  activebackground=BORDER, activeforeground=DANGER,
                  cursor="hand2", padx=8,
                  command=self._clear_all).pack(side="right")

        sep = tk.Frame(right, bg=BORDER, height=1)
        sep.pack(fill="x", padx=16, pady=(0, 4))

        # Filter bar
        fbar = tk.Frame(right, bg=CARD)
        fbar.pack(fill="x", padx=16, pady=(0, 6))
        tk.Label(fbar, text="Filter:", font=self.f_small,
                 bg=CARD, fg=SUBTEXT).pack(side="left")
        self.var_filter = tk.StringVar(value="All")
        filter_opts = ["All"] + CATEGORIES
        style = ttk.Style()
        style.configure("Filter.TCombobox",
                         fieldbackground=SURFACE, background=SURFACE,
                         foreground=TEXT, selectbackground=ACCENT,
                         selectforeground=TEXT, bordercolor=BORDER,
                         arrowcolor=SUBTEXT)
        fcb = ttk.Combobox(fbar, textvariable=self.var_filter,
                           values=filter_opts, state="readonly",
                           font=self.f_small, style="Filter.TCombobox", width=18)
        fcb.pack(side="left", padx=(6, 0), ipady=4)
        fcb.bind("<<ComboboxSelected>>", lambda e: self._refresh_table())

        # Treeview
        cols = ("Date", "Category", "Note", "Amount")
        style = ttk.Style()
        style.configure("Exp.Treeview",
                         background=SURFACE, fieldbackground=SURFACE,
                         foreground=TEXT, rowheight=32,
                         bordercolor=BORDER, borderwidth=0)
        style.configure("Exp.Treeview.Heading",
                         background=BORDER, foreground=SUBTEXT,
                         font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Exp.Treeview", background=[("selected", ACCENT)])

        tree_frame = tk.Frame(right, bg=SURFACE)
        tree_frame.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings",
                                  style="Exp.Treeview", selectmode="browse")
        widths = {"Date": 90, "Category": 150, "Note": 160, "Amount": 90}
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=widths[col],
                             anchor="e" if col == "Amount" else "w")

        sb = ttk.Scrollbar(tree_frame, orient="vertical",
                           command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # Delete selected
        tk.Button(right, text="Delete Selected", font=self.f_small,
                  bg=SURFACE, fg=DANGER, relief="flat",
                  activebackground=BORDER, activeforeground=DANGER,
                  cursor="hand2", pady=4,
                  command=self._delete_selected).pack(pady=(0, 12))

    # ── Logic ──────────────────────────────────────────────────────────────────

    def _add_expense(self):
        raw = self.var_amount.get().strip()
        cat = self.var_cat.get()
        note = self.var_note.get().strip() or "-"
        date = self.var_date.get().strip() or datetime.now().strftime("%d/%m/%Y")

        if not raw:
            messagebox.showwarning("Missing Amount", "Please enter an amount.")
            return
        try:
            amount = float(raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Amount", "Amount must be a positive number.")
            return

        self.expenses.append({
            "date": date, "category": cat,
            "note": note, "amount": amount
        })
        save_expenses(self.expenses)
        self.var_amount.set("")
        self.var_note.set("")
        self._refresh_table()
        self._refresh_summary()

    def _refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        filt = self.var_filter.get()
        for exp in reversed(self.expenses):
            if filt != "All" and exp["category"] != filt:
                continue
            color = CAT_COLORS.get(exp["category"], SUBTEXT)
            self.tree.insert("", "end",
                             values=(exp["date"], exp["category"],
                                     exp["note"], f"₹{exp['amount']:,.2f}"),
                             tags=(exp["category"],))
        for cat, clr in CAT_COLORS.items():
            self.tree.tag_configure(cat, foreground=clr)

    def _refresh_summary(self):
        total = sum(e["amount"] for e in self.expenses)
        self.lbl_total.config(text=f"₹{total:,.2f}")

        for w in self.cat_frame.winfo_children():
            w.destroy()

        cat_totals = defaultdict(float)
        for e in self.expenses:
            cat_totals[e["category"]] += e["amount"]

        if not cat_totals:
            tk.Label(self.cat_frame, text="No expenses yet.",
                     font=self.f_small, bg=CARD, fg=SUBTEXT).pack(pady=4)
            return

        for cat, amt in sorted(cat_totals.items(), key=lambda x: -x[1]):
            row = tk.Frame(self.cat_frame, bg=CARD)
            row.pack(fill="x", pady=2)
            clr = CAT_COLORS.get(cat, SUBTEXT)
            pct = (amt / total * 100) if total else 0

            tk.Label(row, text=cat, font=self.f_small,
                     bg=CARD, fg=clr, width=18, anchor="w").pack(side="left")
            tk.Label(row, text=f"₹{amt:,.0f}  ({pct:.0f}%)",
                     font=self.f_small, bg=CARD, fg=TEXT,
                     anchor="e").pack(side="right")

            # Mini progress bar
            bar_bg = tk.Frame(self.cat_frame, bg=BORDER, height=4)
            bar_bg.pack(fill="x", pady=(0, 2))
            bar_bg.update_idletasks()
            bar_w = max(1, int(bar_bg.winfo_width() * pct / 100))
            tk.Frame(bar_bg, bg=clr, height=4, width=bar_w).place(x=0, y=0)

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Nothing selected", "Click a row to select it first.")
            return
        item = self.tree.item(sel[0])
        vals = item["values"]
        # match by date + category + amount
        for i, e in enumerate(self.expenses):
            if (e["date"] == vals[0] and e["category"] == vals[1]
                    and f"₹{e['amount']:,.2f}" == vals[3]):
                self.expenses.pop(i)
                break
        save_expenses(self.expenses)
        self._refresh_table()
        self._refresh_summary()

    def _clear_all(self):
        if not self.expenses:
            return
        if messagebox.askyesno("Clear All", "Delete all expense records permanently?"):
            self.expenses.clear()
            save_expenses(self.expenses)
            self._refresh_table()
            self._refresh_summary()


# ── Entry ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = ExpenseTracker()
    app.mainloop()