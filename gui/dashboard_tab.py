# gui/dashboard_tab.py
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from analysis.nutrition import sum_nutrition
from analysis.health_metrics import (calculate_bmi, bmi_category,
                                      calculate_bmr, calculate_maintenance,
                                      calorie_balance, predict_weight)
from database.db_handler import get_history


class DashboardTab:
    def __init__(self, notebook, app):
        self.app = app
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="  Dashboard  ")
        self._build()

    def _build(self):
        self.frame.columnconfigure(0, weight=1)

        # Top refresh button
        top = tk.Frame(self.frame)
        top.pack(fill="x", padx=12, pady=(10, 0))
        tk.Label(top, text="Dashboard  —  Results & Graphs",
                 font=("Calibri", 14, "bold")).pack(side="left")
        tk.Button(top, text="Refresh",
                  font=("Calibri", 10),
                  bg="#065A82", fg="white",
                  relief="flat", padx=12, pady=4,
                  cursor="hand2",
                  command=self.on_show).pack(side="right")

        # ── Metric cards row ──────────────────────────────
        cards_frame = tk.Frame(self.frame)
        cards_frame.pack(fill="x", padx=12, pady=8)

        self.card_labels = {}
        card_defs = [
            ("bmi",   "BMI",              "#2C5F2D"),
            ("bmr",   "BMR (kcal/day)",   "#065A82"),
            ("tdee",  "Maintenance kcal", "#6D2E46"),
            ("intake","Today Intake kcal","#B85042"),
        ]
        for key, title, color in card_defs:
            card = tk.Frame(cards_frame, bg=color, padx=12, pady=10)
            card.pack(side="left", fill="both", expand=True, padx=4)
            tk.Label(card, text=title, bg=color, fg="#cccccc",
                     font=("Calibri", 9)).pack()
            lbl = tk.Label(card, text="—", bg=color, fg="white",
                           font=("Calibri", 18, "bold"))
            lbl.pack()
            self.card_labels[key] = lbl

        # ── Balance + prediction text ─────────────────────
        self.lbl_balance = tk.Label(self.frame, text="",
                                     font=("Calibri", 11, "bold"))
        self.lbl_balance.pack(pady=(2, 0))

        self.lbl_predict = tk.Label(self.frame, text="",
                                     font=("Calibri", 10), fg="gray")
        self.lbl_predict.pack(pady=(0, 4))

        # ── Three graphs in one row ───────────────────────
        graphs_row = tk.Frame(self.frame)
        graphs_row.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        graphs_row.columnconfigure(0, weight=1)
        graphs_row.columnconfigure(1, weight=1)
        graphs_row.columnconfigure(2, weight=1)

        self.pie_frame = tk.LabelFrame(graphs_row, text=" Macro Split ",
                                        font=("Calibri", 10, "bold"),
                                        padx=4, pady=4)
        self.pie_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 4))

        self.bar_frame = tk.LabelFrame(graphs_row, text=" Intake vs Maintenance ",
                                        font=("Calibri", 10, "bold"),
                                        padx=4, pady=4)
        self.bar_frame.grid(row=0, column=1, sticky="nsew", padx=4)

        self.hist_frame = tk.LabelFrame(graphs_row, text=" Calorie History ",
                                         font=("Calibri", 10, "bold"),
                                         padx=4, pady=4)
        self.hist_frame.grid(row=0, column=2, sticky="nsew", padx=(4, 0))

    # ── Refresh ───────────────────────────────────────────

    def on_show(self):
        if not self.app.user:
            self.lbl_balance.config(text="Please fill in your profile first.",
                                     fg="gray")
            return

        u = self.app.user
        bmi  = calculate_bmi(u["weight"], u["height"])
        bmr  = calculate_bmr(u["weight"], u["height"], u["age"], u["gender"])
        tdee = calculate_maintenance(bmr, u["activity"])
        t    = sum_nutrition(self.app.session_logs)

        self.card_labels["bmi"].config(text=f"{bmi}\n{bmi_category(bmi)}")
        self.card_labels["bmr"].config(text=str(bmr))
        self.card_labels["tdee"].config(text=str(tdee))
        self.card_labels["intake"].config(text=str(t["calories"]))

        bal = calorie_balance(t["calories"], tdee)
        diff = bal["difference"]
        color = "#2C5F2D" if bal["status"] == "Surplus" else \
                "#B85042" if bal["status"] == "Deficit" else "#065A82"
        sign = "+" if diff > 0 else ""
        self.lbl_balance.config(
            text=f"Calorie Balance:  {sign}{diff} kcal  ({bal['status']})",
            fg=color
        )

        pred = predict_weight(diff)
        self.lbl_predict.config(
            text=f"Estimated weight change:  {pred['weekly']:+.2f} kg/week   {pred['monthly']:+.2f} kg/month"
                 f"   (estimate only)"
        )

        self._draw_pie(t)
        self._draw_bar(t["calories"], tdee)
        self._draw_history()

    # ── Graph 1 — Macro Pie ───────────────────────────────

    def _draw_pie(self, totals):
        for w in self.pie_frame.winfo_children():
            w.destroy()
        fig, ax = plt.subplots(figsize=(2.8, 2.5))
        p = totals["protein"]
        c = totals["carbs"]
        f = totals["fat"]
        if p + c + f == 0:
            ax.text(0.5, 0.5, "No data", ha="center", va="center",
                    transform=ax.transAxes, color="gray")
            ax.axis("off")
        else:
            ax.pie([p, c, f],
                   labels=["Protein", "Carbs", "Fat"],
                   colors=["#2C5F2D", "#065A82", "#B85042"],
                   autopct="%1.0f%%", startangle=140,
                   textprops={"fontsize": 8})
        fig.tight_layout(pad=0.3)
        canvas = FigureCanvasTkAgg(fig, master=self.pie_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

    # ── Graph 2 — Intake vs Maintenance Bar ───────────────

    def _draw_bar(self, intake, maintenance):
        for w in self.bar_frame.winfo_children():
            w.destroy()
        fig, ax = plt.subplots(figsize=(2.8, 2.5))
        bars = ax.bar(["Intake", "Maintenance"],
                      [intake, maintenance],
                      color=["#065A82", "#97BC62"],
                      width=0.4, edgecolor="white")
        for bar, val in zip(bars, [intake, maintenance]):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 15,
                    f"{val:.0f}", ha="center", fontsize=8, fontweight="bold")
        ax.set_ylabel("kcal", fontsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(labelsize=8)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        fig.tight_layout(pad=0.3)
        canvas = FigureCanvasTkAgg(fig, master=self.bar_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

    # ── Graph 3 — History Line Chart ──────────────────────

    def _draw_history(self):
        for w in self.hist_frame.winfo_children():
            w.destroy()
        fig, ax = plt.subplots(figsize=(2.8, 2.5))

        if not self.app.db or not self.app.user:
            ax.text(0.5, 0.5, "No history\navailable",
                    ha="center", va="center",
                    transform=ax.transAxes, color="gray", fontsize=9)
            ax.axis("off")
        else:
            logs = get_history(self.app.db, self.app.user["name"])
            if not logs:
                ax.text(0.5, 0.5, "No history\nyet",
                        ha="center", va="center",
                        transform=ax.transAxes, color="gray", fontsize=9)
                ax.axis("off")
            else:
                logs_sorted = sorted(logs, key=lambda x: x["date"])
                dates    = [l["date"][5:] for l in logs_sorted]
                calories = [l["calories"] for l in logs_sorted]
                ax.plot(dates, calories, color="#065A82",
                        marker="o", markersize=4, linewidth=1.8)
                ax.set_ylabel("kcal", fontsize=8)
                ax.tick_params(labelsize=7, axis="x", rotation=30)
                ax.tick_params(labelsize=8, axis="y")
                ax.spines["top"].set_visible(False)
                ax.spines["right"].set_visible(False)
                ax.grid(axis="y", linestyle="--", alpha=0.4)

        fig.tight_layout(pad=0.3)
        canvas = FigureCanvasTkAgg(fig, master=self.hist_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)
