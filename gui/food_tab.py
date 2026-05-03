# gui/food_tab.py
import tkinter as tk
from tkinter import ttk, messagebox
from analysis.nutrition import (load_food_data, get_food_names,
                                 get_food_row, calculate_nutrition, sum_nutrition)
from database.db_handler import save_log
from config import UNIT_GRAM


class FoodTab:
    def __init__(self, notebook, app):
        self.app = app
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="  Food Log  ")
        self.food_df = None
        self._build()

    def _build(self):
        self.frame.columnconfigure(0, weight=1)
        self.frame.columnconfigure(1, weight=2)
        self.frame.rowconfigure(0, weight=1)

        # ── Left panel ────────────────────────────────────
        left = tk.LabelFrame(self.frame, text=" Search & Add Food ",
                             font=("Calibri", 11, "bold"), padx=10, pady=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(12, 6), pady=12)

        tk.Label(left, text="Search:", font=("Calibri", 10)).pack(anchor="w")
        self.v_search = tk.StringVar()
        self.v_search.trace("w", self._filter)
        tk.Entry(left, textvariable=self.v_search,
                 font=("Calibri", 10), relief="solid", bd=1,
                 width=28).pack(fill="x", pady=(2, 6))

        listframe = tk.Frame(left)
        listframe.pack(fill="both", expand=True)
        self.listbox = tk.Listbox(listframe, font=("Calibri", 10),
                                   height=12, relief="solid", bd=1,
                                   selectbackground="#2C5F2D",
                                   selectforeground="white",
                                   activestyle="none")
        self.listbox.pack(side="left", fill="both", expand=True)
        sb = tk.Scrollbar(listframe, command=self.listbox.yview)
        sb.pack(side="right", fill="y")
        self.listbox.configure(yscrollcommand=sb.set)
        self.listbox.bind("<<ListboxSelect>>", self._on_select)

        self.lbl_unit = tk.Label(left, text="", font=("Calibri", 9), fg="gray")
        self.lbl_unit.pack(anchor="w", pady=(6, 0))

        qty_row = tk.Frame(left)
        qty_row.pack(fill="x", pady=6)
        tk.Label(qty_row, text="Quantity:", font=("Calibri", 10)).pack(side="left")
        self.v_qty = tk.StringVar(value="100")
        tk.Entry(qty_row, textvariable=self.v_qty,
                 font=("Calibri", 10), relief="solid", bd=1,
                 width=8).pack(side="left", padx=8)

        # Preview label
        self.lbl_preview = tk.Label(left, text="Select a food to preview",
                                     font=("Calibri", 9), fg="gray",
                                     justify="left")
        self.lbl_preview.pack(anchor="w", pady=(0, 6))

        tk.Button(left, text="Add to Log",
                  font=("Calibri", 11, "bold"),
                  bg="#2C5F2D", fg="white",
                  relief="flat", padx=14, pady=6,
                  cursor="hand2",
                  command=self._add_food).pack(fill="x", pady=(4, 0))

        # ── Right panel ───────────────────────────────────
        right = tk.LabelFrame(self.frame, text=" Today's Log ",
                              font=("Calibri", 11, "bold"), padx=10, pady=10)
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 12), pady=12)

        cols = ("Food", "Qty", "Unit", "Kcal", "Protein", "Carbs", "Fat")
        self.tree = ttk.Treeview(right, columns=cols,
                                  show="headings", height=12)
        widths = {"Food": 170, "Qty": 55, "Unit": 65,
                  "Kcal": 60, "Protein": 65, "Carbs": 60, "Fat": 55}
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=widths[c], anchor="center")

        style = ttk.Style()
        style.configure("Treeview", font=("Calibri", 10), rowheight=24)
        style.configure("Treeview.Heading", font=("Calibri", 10, "bold"))

        tsb = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        tsb.pack(side="right", fill="y")

        # Totals bar
        self.lbl_totals = tk.Label(right,
            text="Total:  0 kcal   |   Protein: 0g   |   Carbs: 0g   |   Fat: 0g",
            font=("Calibri", 10, "bold"), fg="#2C5F2D")
        self.lbl_totals.pack(pady=(8, 4))

        # Buttons row
        btn_row = tk.Frame(right)
        btn_row.pack(fill="x")
        tk.Button(btn_row, text="Clear All",
                  font=("Calibri", 10),
                  bg="#b85042", fg="white",
                  relief="flat", padx=12, pady=5,
                  cursor="hand2",
                  command=self._clear).pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="Save Log to MongoDB",
                  font=("Calibri", 10, "bold"),
                  bg="#065A82", fg="white",
                  relief="flat", padx=12, pady=5,
                  cursor="hand2",
                  command=self._save).pack(side="left")

    # ── Internal methods ──────────────────────────────────

    def _load_data(self):
        if self.food_df is None:
            self.food_df = load_food_data()
            self.app.food_df = self.food_df
            self._populate(get_food_names(self.food_df))

    def _populate(self, names):
        self.listbox.delete(0, tk.END)
        for n in names:
            self.listbox.insert(tk.END, n)

    def _filter(self, *_):
        if self.food_df is None:
            return
        q = self.v_search.get().lower()
        filtered = [n for n in get_food_names(self.food_df) if q in n.lower()]
        self._populate(filtered)

    def _on_select(self, _):
        try:
            name = self.listbox.get(self.listbox.curselection()[0])
        except (IndexError, tk.TclError):
            return
        row = get_food_row(self.food_df, name)
        if not row:
            return
        unit = "g / ml" if int(row["unit_type"]) == UNIT_GRAM else "piece(s)"
        self.lbl_unit.config(text=f"Unit type: {row['unit_label']}   Enter quantity in {unit}")
        self._update_preview(row)

    def _update_preview(self, row):
        try:
            qty = float(self.v_qty.get())
        except ValueError:
            return
        r = calculate_nutrition(row, qty)
        self.lbl_preview.config(
            text=f"Cal: {r['calories']} kcal   Pro: {r['protein']}g   Carbs: {r['carbs']}g   Fat: {r['fat']}g",
            fg="#065A82"
        )

    def _add_food(self):
        if not self.app.user:
            messagebox.showwarning("No Profile", "Please fill in your profile first.")
            return
        try:
            name = self.listbox.get(self.listbox.curselection()[0])
        except (IndexError, tk.TclError):
            messagebox.showwarning("No Food", "Please select a food item.")
            return
        try:
            qty = float(self.v_qty.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Bad Quantity", "Please enter a valid quantity greater than 0.")
            return

        row = get_food_row(self.food_df, name)
        result = calculate_nutrition(row, qty)
        self.app.session_logs.append(result)
        self._refresh_table()

    def _refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for e in self.app.session_logs:
            unit = "gram" if e["unit_type"] == UNIT_GRAM else "piece"
            self.tree.insert("", "end", values=(
                e["food_name"], e["quantity"], unit,
                e["calories"], e["protein"], e["carbs"], e["fat"]
            ))
        t = sum_nutrition(self.app.session_logs)
        self.app.totals = t
        self.lbl_totals.config(
            text=f"Total:  {t['calories']} kcal   |   Protein: {t['protein']}g   |   Carbs: {t['carbs']}g   |   Fat: {t['fat']}g"
        )

    def _clear(self):
        if messagebox.askyesno("Clear", "Remove all entries?"):
            self.app.session_logs = []
            self.app.totals = {}
            self._refresh_table()

    def _save(self):
        if self.app.db is None or not self.app.user:
            messagebox.showwarning("No Profile", "Please fill in your profile first.")
            return
        if not self.app.session_logs:
            messagebox.showwarning("Empty", "No food entries to save.")
            return
        if self.app.db is None:
            messagebox.showwarning("No Database", "MongoDB is offline. Cannot save.")
            return
        t = sum_nutrition(self.app.session_logs)
        if save_log(self.app.db, self.app.user["name"],
                    self.app.session_logs, t):
            messagebox.showinfo("Saved", f"{len(self.app.session_logs)} entries saved to MongoDB.")
        else:
            messagebox.showerror("Error", "Could not save to MongoDB.")

    def on_show(self):
        self._load_data()
        self._refresh_table()
