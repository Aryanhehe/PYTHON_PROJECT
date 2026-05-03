# main.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
from tkinter import ttk, messagebox
from config import APP_TITLE, APP_WIDTH, APP_HEIGHT
from database.db_handler import get_database
from gui.profile_tab   import ProfileTab
from gui.food_tab      import FoodTab
from gui.dashboard_tab import DashboardTab


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(APP_TITLE)
        self.root.geometry(f"{APP_WIDTH}x{APP_HEIGHT}")
        self.root.resizable(False, False)

        # Shared state
        self.user         = None 
        self.session_logs = []     
        self.totals       = {}    
        self.food_df      = None   

        # Connect MongoDB
        self.db = get_database()
        if self.db is None:
            messagebox.showwarning(
                "MongoDB Offline",
                "Could not connect to MongoDB on localhost:27017.\n"
                "The app will work but logs will not be saved."
            )

        self._build()

    def _build(self):
        # Title bar
        title_bar = tk.Frame(self.root, bg="#2C5F2D", height=48)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)
        tk.Label(title_bar,
                 text="Smart Nutrition Analyser & Calories Tracker",
                 bg="#2C5F2D", fg="white",
                 font=("Calibri", 14, "bold")).pack(side="left", padx=16, pady=10)

        db_text  = "MongoDB Connected" if self.db is not None else "MongoDB Offline"
        db_color = "#a8d8a8" if self.db is not None else "#ffaaaa"
        tk.Label(title_bar, text=db_text,
                 bg="#2C5F2D", fg=db_color,
                 font=("Calibri", 9)).pack(side="right", padx=16)

        # Notebook tabs
        style = ttk.Style()
        style.configure("TNotebook.Tab", font=("Calibri", 11), padding=[12, 4])

        self.nb = ttk.Notebook(self.root)
        self.nb.pack(fill="both", expand=True, padx=8, pady=8)

        self.profile_tab   = ProfileTab(self.nb, self)
        self.food_tab      = FoodTab(self.nb, self)
        self.dashboard_tab = DashboardTab(self.nb, self)

        # Refresh dashboard when switching to it
        self.nb.bind("<<NotebookTabChanged>>", self._on_tab_change)

    def _on_tab_change(self, _):
        tab = self.nb.index(self.nb.select())
        if tab == 1:
            self.food_tab.on_show()
        elif tab == 2:
            self.dashboard_tab.on_show()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
