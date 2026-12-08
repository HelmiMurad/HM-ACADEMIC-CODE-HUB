
import tkinter as tk
from tkinter import ttk, messagebox
import random
from datetime import datetime


# ==================================
# 1. Base Class
# ==================================
class Patient:

    def __init__(self, name, age):
        self.name = name
        self.age = age

    def get_info(self):
        return (self.name, self.age)


# ==================================
# 2. Child Class - Inheritance
# ==================================
class PatientMonitor(Patient):

    def __init__(self, name, age):
        super().__init__(name, age)

        self.history = []
        self.alerts = []

    # Read IoT Sensors
    def read_sensors(self):

        reading = {
            "heart": random.randint(60, 130),
            "temperature": round(random.uniform(36, 39), 1),
            "oxygen": random.randint(88, 100),
            "pressure": random.randint(90, 170),
            "time": datetime.now().strftime("%H:%M:%S")
        }

        self.history.append(reading)
        return reading

    # AI Analysis
    def analyze_health(self, data):

        alerts = []

        if data["heart"] < 50 or data["heart"] > 120:
            alerts.append("Abnormal Heart Rate")

        if data["temperature"] >= 38:
            alerts.append("High Temperature")

        if data["oxygen"] < 94:
            alerts.append("Low Oxygen")

        if data["pressure"] < 90 or data["pressure"] > 140:
            alerts.append("Abnormal Blood Pressure")

        if (
            data["oxygen"] < 90
            or data["heart"] > 140
            or data["pressure"] >= 180
        ):
            status = "HIGH RISK"
        elif alerts:
            status = "WARNING"
        else:
            status = "NORMAL"

        self.alerts.extend(alerts)

        return status, alerts

    # Generate Report
    def generate_report(self):

        if not self.history:
            return "No readings available."

        report = []

        for key in ["heart", "temperature", "oxygen", "pressure"]:
            average = sum(
                item[key] for item in self.history
            ) / len(self.history)

            report.append(f"{key}: {average:.2f}")

        return "\n".join(report)


# ==================================
# 3. GUI Class
# ==================================
class PatientApp:

    def __init__(self, root):

        self.root = root
        self.root.title("IoT & AI Patient Monitoring System")
        self.root.geometry("850x650")
        self.root.configure(bg="#eaf2f8")

        self.patient = None

        self.create_widgets()

    # Create GUI
    def create_widgets(self):

        title = tk.Label(
            self.root,
            text="PATIENT MONITORING SYSTEM",
            font=("Arial", 20, "bold"),
            bg="#154360",
            fg="white",
            pady=15
        )
        title.pack(fill="x")

        form = tk.Frame(self.root, bg="#eaf2f8")
        form.pack(pady=15)

        tk.Label(
            form, text="Patient Name:",
            font=("Arial", 12), bg="#eaf2f8"
        ).grid(row=0, column=0, padx=10, pady=8)

        self.name_entry = tk.Entry(form, font=("Arial", 12))
        self.name_entry.grid(row=0, column=1, padx=10)

        tk.Label(
            form, text="Patient Age:",
            font=("Arial", 12), bg="#eaf2f8"
        ).grid(row=1, column=0, padx=10, pady=8)

        self.age_entry = tk.Entry(form, font=("Arial", 12))
        self.age_entry.grid(row=1, column=1, padx=10)

        buttons = tk.Frame(self.root, bg="#eaf2f8")
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="Add Patient",
            command=self.add_patient,
            bg="#2874a6",
            fg="white",
            font=("Arial", 11, "bold"),
            width=15
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            buttons,
            text="Read Sensors",
            command=self.take_reading,
            bg="#148f77",
            fg="white",
            font=("Arial", 11, "bold"),
            width=15
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            buttons,
            text="Show Report",
            command=self.show_report,
            bg="#7d3c98",
            fg="white",
            font=("Arial", 11, "bold"),
            width=15
        ).grid(row=0, column=2, padx=5)

        columns = (
            "time", "heart", "temperature",
            "oxygen", "pressure", "status"
        )

        self.table = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings",
            height=10
        )

        headings = {
            "time": "Time",
            "heart": "Heart Rate",
            "temperature": "Temperature",
            "oxygen": "Oxygen",
            "pressure": "Blood Pressure",
            "status": "AI Status"
        }

        for col in columns:
            self.table.heading(col, text=headings[col])
            self.table.column(col, width=125, anchor="center")

        self.table.pack(padx=15, pady=15, fill="x")

        self.status_label = tk.Label(
            self.root,
            text="System Ready",
            font=("Arial", 14, "bold"),
            bg="#eaf2f8",
            fg="#154360"
        )
        self.status_label.pack(pady=10)

        self.report_box = tk.Text(
            self.root,
            height=7,
            width=85,
            font=("Arial", 11)
        )
        self.report_box.pack(padx=15, pady=10)

    # Add Patient
    def add_patient(self):

        name = self.name_entry.get().strip()
        age = self.age_entry.get().strip()

        if not name or not age:
            messagebox.showerror(
                "Error", "Please enter patient name and age"
            )
            return

        try:
            age = int(age)
            if not 1 <= age <= 120:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Error", "Enter a valid age"
            )
            return

        self.patient = PatientMonitor(name, age)

        self.table.delete(*self.table.get_children())
        self.report_box.delete("1.0", tk.END)

        self.status_label.config(
            text=f"Patient Added: {name}",
            fg="#148f77"
        )

        messagebox.showinfo(
            "Success", "Patient added successfully"
        )

    # Read Sensors
    def take_reading(self):

        if self.patient is None:
            messagebox.showwarning(
                "Warning", "Add a patient first"
            )
            return

        data = self.patient.read_sensors()

        status, alerts = self.patient.analyze_health(data)

        self.table.insert(
            "",
            tk.END,
            values=(
                data["time"],
                data["heart"],
                data["temperature"],
                data["oxygen"],
                data["pressure"],
                status
            )
        )

        if status == "HIGH RISK":
            color = "#c0392b"
        elif status == "WARNING":
            color = "#d68910"
        else:
            color = "#148f77"

        self.status_label.config(
            text=f"AI Analysis: {status}",
            fg=color
        )

        if alerts:
            messagebox.showwarning(
                "Health Alert",
                "\n".join(alerts)
            )

    # Show Report
    def show_report(self):

        if self.patient is None:
            messagebox.showerror(
                "Error", "No patient registered"
            )
            return

        report = self.patient.generate_report()

        self.report_box.delete("1.0", tk.END)

        self.report_box.insert(
            tk.END,
            f"PATIENT: {self.patient.name}\n"
            f"AGE: {self.patient.age}\n"
            f"TOTAL READINGS: {len(self.patient.history)}\n\n"
            f"AVERAGE READINGS:\n{report}"
        )


# ==================================
# Run Application
# ==================================
if __name__ == "__main__":

    window = tk.Tk()

    app = PatientApp(window)

    window.mainloop()
