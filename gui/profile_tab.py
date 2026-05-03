# gui/profile_tab.py
import tkinter as tk
from tkinter import ttk, messagebox
from config import ACTIVITY_MULTIPLIERS


class ProfileTab:
    def __init__(self, notebook, app):
        self.app = app
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="  Profile  ")
        self._build()

    def _build(self):
        # Heading
        tk.Label(self.frame, text="User Profile",
                 font=("Calibri", 16, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(20, 4))
        tk.Label(self.frame, text="Fill in your details and click Save",
                 font=("Calibri", 10), fg="gray").grid(
            row=1, column=0, columnspan=2, pady=(0, 16))

        # Form fields
        fields = [
            ("Name",            "v_name",     None),
            ("Age  (years)",    "v_age",      None),
            ("Weight  (kg)",    "v_weight",   None),
            ("Height  (cm)",    "v_height",   None),
        ]
        self.vars = {}
        for i, (label, attr, _) in enumerate(fields):
            row = i + 2
            tk.Label(self.frame, text=label, font=("Calibri", 11),
                     anchor="w", width=18).grid(
                row=row, column=0, sticky="w", padx=(40, 10), pady=6)
            var = tk.StringVar()
            self.vars[attr] = var
            tk.Entry(self.frame, textvariable=var,
                     font=("Calibri", 11), width=24,
                     relief="solid", bd=1).grid(
                row=row, column=1, sticky="w", pady=6)

        # Gender radio
        tk.Label(self.frame, text="Gender", font=("Calibri", 11),
                 anchor="w", width=18).grid(
            row=6, column=0, sticky="w", padx=(40, 10), pady=6)
        self.v_gender = tk.StringVar(value="Male")
        gf = tk.Frame(self.frame)
        gf.grid(row=6, column=1, sticky="w")
        for g in ("Male", "Female"):
            tk.Radiobutton(gf, text=g, variable=self.v_gender, value=g,
                           font=("Calibri", 11)).pack(side="left", padx=(0, 16))

        # Activity dropdown
        tk.Label(self.frame, text="Activity Level", font=("Calibri", 11),
                 anchor="w", width=18).grid(
            row=7, column=0, sticky="w", padx=(40, 10), pady=6)
        self.v_activity = tk.StringVar(value=list(ACTIVITY_MULTIPLIERS.keys())[2])
        ttk.Combobox(self.frame, textvariable=self.v_activity,
                     values=list(ACTIVITY_MULTIPLIERS.keys()),
                     state="readonly", width=34,
                     font=("Calibri", 10)).grid(
            row=7, column=1, sticky="w", pady=6)

        # Error label
        self.lbl_err = tk.Label(self.frame, text="", fg="red",
                                font=("Calibri", 10))
        self.lbl_err.grid(row=8, column=0, columnspan=2, pady=(4, 0))

        # Save button
        tk.Button(self.frame, text="Save Profile",
                  font=("Calibri", 11, "bold"),
                  bg="#2C5F2D", fg="white",
                  relief="flat", padx=20, pady=8,
                  cursor="hand2",
                  command=self._save).grid(
            row=9, column=0, columnspan=2, pady=18)

        # Status label
        self.lbl_status = tk.Label(self.frame, text="No profile saved yet.",
                                   font=("Calibri", 10), fg="gray")
        self.lbl_status.grid(row=10, column=0, columnspan=2)

    def _save(self):
        self.lbl_err.config(text="")
        name   = self.vars["v_name"].get().strip()
        age    = self.vars["v_age"].get().strip()
        weight = self.vars["v_weight"].get().strip()
        height = self.vars["v_height"].get().strip()

        if not name:
            self.lbl_err.config(text="Name cannot be empty.")
            return
        try:
            age    = int(age)
            weight = float(weight)
            height = float(height)
        except ValueError:
            self.lbl_err.config(text="Age must be a whole number. Weight and Height must be numbers.")
            return
        if not (5 <= age <= 100):
            self.lbl_err.config(text="Age must be between 5 and 100.")
            return
        if not (20 <= weight <= 300):
            self.lbl_err.config(text="Weight must be between 20 and 300 kg.")
            return
        if not (100 <= height <= 250):
            self.lbl_err.config(text="Height must be between 100 and 250 cm.")
            return

        self.app.user = {
            "name":     name,
            "age":      age,
            "weight":   weight,
            "height":   height,
            "gender":   self.v_gender.get(),
            "activity": self.v_activity.get(),
        }
        self.lbl_status.config(
            text=f"Profile saved for {name}  |  {weight} kg  |  {height} cm  |  {self.v_gender.get()}",
            fg="#2C5F2D"
        )
        messagebox.showinfo("Saved", f"Profile saved for {name}.\nYou can now go to Food Log.")
