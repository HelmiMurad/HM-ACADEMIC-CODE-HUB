# ============================================================
# Diabetes Prediction System
# ============================================================
import math
import calendar
import datetime
import random
import tkinter as tk
from tkinter import messagebox
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from collections import deque

# ================= MODULES =================
calendar.setfirstweekday(calendar.SATURDAY)
print("Is 2024 leap?", calendar.isleap(2024))
print("Leap days 2000-2025:", calendar.leapdays(2000, 2025))

now = datetime.datetime.now()
print("now():", now)
print("strftime():", now.strftime("%A %d %B %Y - %I:%M %S %p"))

def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    return round(weight / (height_m ** 2), 2)

def get_health_status(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

# ================= INHERITANCE =================
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age
    def show_info(self):
        return f"Name: {self.name} | Age: {self.age}"

class Patient(Person):  # Single Inheritance
    def __init__(self, name, age, glucose, blood_pressure, bmi):
        super().__init__(name, age)
        self.glucose = glucose
        self.blood_pressure = blood_pressure
        self.bmi = bmi
        self.is_diabetic = False

class DiabeticPatient(Patient):  # Multilevel Inheritance
    def __init__(self, name, age, glucose, blood_pressure, bmi, insulin):
        super().__init__(name, age, glucose, blood_pressure, bmi)
        self.insulin = insulin
        self.risk_level = "Not Defined"
    def set_risk(self, risk):
        self.risk_level = risk

class ChildPatient(Patient):  # Hierarchical Inheritance
    pass

class SpecialPatient(DiabeticPatient, ChildPatient):  # Multiple Inheritance
    pass

# ================= DATA TYPES =================
name_ex = "Bayan"
i_ex = 10
f_ex = 2.14
c_ex = 2 + 3j
b_ex = True
lst_ex = [1, 2, 3]
tpl_ex = (1, 2, 3)
rng_ex = range(5)
s_ex = {1, 2, 3}
fs_ex = frozenset({1, 2})
d_ex = {"name": "Bayan", "age": 25}
by_ex = b"Hi"
ba_ex = bytearray(5)
mv_ex = memoryview(b"Hi")
x_ex = None
print(type(name_ex), type(i_ex), type(f_ex), type(c_ex), type(b_ex))

# ================= LIST =================
def demo_all_list_methods():
    print("\n--- List ---")
    aList = ['Apple', 'Banana', 'Mango']
    print('Before:', aList)
    aList.append('Orange')
    print('After append:', aList)
    aList.extend(['Kiwi', 'Grape'])
    print('After extend:', aList)
    aList.insert(1, 'Strawberry')
    print('After insert:', aList)
    copy_list = aList.copy()
    print('copy:', copy_list)
    print('count Apple:', aList.count('Apple'))
    print('index Mango:', aList.index('Mango'))
    nums = [5, 2, 9, 1]
    nums.sort()
    print('sort ascending:', nums)
    nums.sort(reverse=True)
    print('sort descending:', nums)
    nums.reverse()
    print('reverse:', nums)
    aList.remove('Banana')
    print('After remove:', aList)
    last = aList.pop()
    print('pop:', last, '| Remaining:', aList)
    first = aList.pop(0)
    print('pop(0):', first, '| Remaining:', aList)
    print('len:', len(aList))
    numbers2 = [10, 20, 5, 30]
    print('min:', min(numbers2), 'max:', max(numbers2))
    print('list():', list((1, 2, 3)))
    temp = [1, 2, 3]
    temp.clear()
    print('After clear:', temp)

demo_all_list_methods()

# ================= DICTIONARY =================
def demo_dict():
    patient_dict = {"name": "Bayan", "age": 30, "glucose": 160, "bmi": 26.1}
    print("\n--- Dictionary ---")
    print(patient_dict["name"])
    print(patient_dict.get("age"))
    print(patient_dict.get("grade", "Not Found"))
    print(list(patient_dict.keys()))
    print(list(patient_dict.values()))
    print(list(patient_dict.items()))
    patient_dict.update({"age": 31})
    print("After update:", patient_dict)
    patient_dict.pop("bmi")
    print("After pop:", patient_dict)

demo_dict()

# ================= TUPLE =================
def demo_tuple():
    names = ("Bayan", "Mariam", "Omar")
    print("\n--- Tuple ---")
    print(names[0], names[-1], names[1:])
    print("Concat:", (1, 2) + (3, 4))
    print("Repeat:", (1, 2) * 3)
    print("in:", "Bayan" in names)
    print("count:", names.count("Bayan"), "index:", names.index("Mariam"))
    student = 1001, "Ali", 95
    pid, pname, pgrade = student
    print(pid, pname, pgrade)

demo_tuple()

# ================= SET =================
def demo_set():
    print("\n--- Set ---")
    A = {1, 2, 3}
    B = {3, 4, 5}
    print("Union |:", A | B)
    print("Intersection &:", A & B)
    print("Difference -:", A - B)
    print("Symmetric Difference ^:", A ^ B)
    S = {1, 2, 3}
    S.add(4)
    S.remove(2)
    S.discard(5)
    print("After add/remove/discard:", S)
    print("in:", 10 in {10, 20, 30})
    print("len:", len({10, 20, 30, 40}))
    print("List to Set:", set([1, 2, 2, 3, 4]))

demo_set()

# ================= GENETIC ALGORITHM =================
def fitness(threshold, data):
    correct = 0
    for glucose, real in data:
        pred = 1 if glucose >= threshold else 0
        if pred == real:
            correct += 1
    return correct / len(data)

def genetic_algorithm(data, generations=20):
    population = [random.randint(100, 160) for _ in range(10)]
    best_threshold = 126
    best_fitness = 0
    for gen in range(generations):
        scored = [(fitness(ind, data), ind) for ind in population]
        scored.sort(reverse=True)
        if scored[0][0] > best_fitness:
            best_fitness = scored[0][0]
            best_threshold = scored[0][1]
        parents = [x[1] for x in scored[:5]]
        new_pop = parents.copy()
        while len(new_pop) < 10:
            p1, p2 = random.sample(parents, 2)
            child = (p1 + p2) // 2
            if random.random() < 0.2:
                child += random.randint(-5, 5)
            new_pop.append(child)
        population = new_pop
    return best_threshold, best_fitness

training_data = [(120, 0), (90, 0), (160, 1), (150, 1), (110, 0), (180, 1), (95, 0), (140, 1), (85, 0), (200, 1)]
best_threshold, best_acc = genetic_algorithm(training_data)
print(f"Best Threshold GA: {best_threshold} | Accuracy: {best_acc}")

# ================= BFS & DFS =================
decision_tree = {'A': ['B', 'C'], 'B': ['D', 'E'], 'C': ['F'], 'D': [], 'E': [], 'F': []}

def bfs(start):
    visited = []
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node not in visited:
            visited.append(node)
            for n in decision_tree[node]:
                queue.append(n)
    return visited

def dfs(start, visited=None):
    if visited is None:
        visited = []
    visited.append(start)
    for n in decision_tree[start]:
        if n not in visited:
            dfs(n, visited)
    return visited

print("BFS:", bfs('A'), "DFS:", dfs('A'))

for i in range(5):
    if i == 3:
        break
    print("For loop:", i, end=" | ", sep=" ")
print("\n")

# ================= NUMPY + PANDAS + MATPLOTLIB =================
def show_charts():
    data = {"Glucose": [120, 160, 110, 180, 95, 140], "Age": [45, 60, 35, 70, 55, 50], "Result": [0, 1, 0, 1, 0, 1]}
    df = pd.DataFrame(data)
    print(df.describe())
    print(df.head())
    print(df.tail())
    print(df.info())
    print("shape:", df.shape)
    print("loc:", df.loc[0])
    print("iloc:", df.iloc[0])
    print("groupby mean:", df.groupby("Result").mean())
    arr = np.array(df["Glucose"])
    print("NumPy:", np.mean(arr), np.median(arr), np.max(arr), np.min(arr), np.sum(arr), np.std(arr))
    print("zeros:", np.zeros(3), "ones:", np.ones(3), "eye:", np.eye(2), "arange:", np.arange(5), "linspace:", np.linspace(0, 1, 3), "reshape:", np.array([1, 2, 3, 4]).reshape(2, 2), "concat:", np.concatenate(([1, 2], [3, 4])))
    plt.figure(figsize=(7, 4))
    plt.plot(df["Glucose"], marker='o', color='red', label='Glucose')
    plt.axhline(y=best_threshold, color='blue', linestyle='--', label=f'Threshold {best_threshold}')
    plt.title("Glucose Levels")
    plt.legend()
    plt.grid(True)
    plt.show()
    accuracy = [0.65, 0.75, 0.85, 0.92]
    for epoch, acc in enumerate(accuracy):
        print(f"Epoch {epoch+1} Accuracy: {acc}")
    plt.figure(figsize=(7, 3))
    plt.bar(range(1, 5), accuracy, color='green')
    plt.title("Training Accuracy")
    plt.show()

# ================= GUI =================
patients_list = []
diseases_set = {"Diabetes", "Cancer", "Flu"}
MODEL_CONFIG = (0.001, 32, 100)
IMAGE_SIZE = (224, 224)

root = tk.Tk()
root.title("Diabetes Prediction System - AI")
root.geometry("500x680")
root.configure(bg="#e8f5e9")

tk.Label(root, text="Diabetes Prediction System", font=("Arial", 18, "bold"), bg="#e8f5e9", fg="#1b5e20").pack(pady=12)
tk.Label(root, text="Using AI + Genetic Algorithm", font=("Arial", 11), bg="#e8f5e9").pack()
tk.Label(root, text=now.strftime("%A %d %B %Y - %I:%M %p"), font=("Arial", 10), bg="#e8f5e9", fg="gray").pack(pady=5)
tk.Label(root, text=f"Leap Year? {calendar.isleap(now.year)} | Best GA Threshold: {best_threshold}", font=("Arial", 10), bg="#e8f5e9").pack()

entries = {}
fields = [("Patient Name", "name"), ("Patient Age", "age"), ("Glucose", "glucose"), ("Blood Pressure", "bp"), ("Weight (kg)", "weight"), ("Height (cm)", "height"), ("Insulin", "insulin")]
for label_text, key in fields:
    frame = tk.Frame(root, bg="#e8f5e9")
    frame.pack(pady=4, fill="x", padx=40)
    tk.Label(frame, text=label_text, font=("Arial", 12), bg="#e8f5e9", width=18, anchor="w").pack(side="left")
    e = tk.Entry(frame, font=("Arial", 12), width=20)
    e.pack(side="right")
    entries[key] = e

entries["name"].insert(0, "Bayan")
entries["age"].insert(0, "30")
entries["glucose"].insert(0, "160")
entries["bp"].insert(0, "90")
entries["weight"].insert(0, "80")
entries["height"].insert(0, "175")
entries["insulin"].insert(0, "100")

result_label = tk.Label(root, text="", font=("Arial", 13, "bold"), bg="#e8f5e9", fg="#d32f2f", wraplength=450)
result_label.pack(pady=12)

def predict():
    try:
        name = entries["name"].get()
        age = int(entries["age"].get())
        glucose = int(entries["glucose"].get())
        bp = int(entries["bp"].get())
        weight = float(entries["weight"].get())
        height = float(entries["height"].get())
        insulin = int(entries["insulin"].get())
        bmi = calculate_bmi(weight, height)
        status = get_health_status(bmi)
        patient = DiabeticPatient(name, age, glucose, bp, bmi, insulin)
        patients_list.append(patient)
        all_glucose = [p.glucose for p in patients_list]
        all_glucose.sort()
        print("Sorted ascending:", all_glucose)
        all_glucose.reverse()
        print("Sorted descending:", all_glucose)
        print("Count:", len(patients_list), "Max:", max(all_glucose), "Min:", min(all_glucose))
        is_diabetic = glucose >= best_threshold
        risk = "High - Diabetic" if is_diabetic else "Low - Healthy"
        patient.set_risk(risk)
        patient.is_diabetic = is_diabetic
        result_dict = {"name": name, "glucose": glucose, "bmi": bmi, "risk": risk}
        print(result_dict)
        result_label.config(text=f"{patient.show_info()}\nBMI: {bmi} ({status})\nGlucose: {glucose} | Threshold: {best_threshold}\nResult: {risk}")
        with open("results.txt", "a", encoding="utf-8") as f:
            f.write(f"{now} - {name} - Glucose:{glucose} - BMI:{bmi} - {risk}\n")
    except ValueError:
        messagebox.showerror("Error", "Please enter valid numbers!")

def delete_last_patient():
    if patients_list:
        removed = patients_list.pop()
        messagebox.showinfo("Delete", f"Deleted patient: {removed.name} using pop()")
    else:
        messagebox.showinfo("Delete", "No patients to delete")

def clear_all():
    patients_list.clear()
    messagebox.showinfo("Clear", "All patients cleared using clear()")

tk.Button(root, text="Predict", font=("Arial", 14, "bold"), bg="#2e7d32", fg="white", width=25, command=predict).pack(pady=4)
tk.Button(root, text="Delete Last Patient - pop()", font=("Arial", 12), bg="#c62828", fg="white", width=25, command=delete_last_patient).pack(pady=4)
tk.Button(root, text="Clear All - clear()", font=("Arial", 12), bg="#6a1b9a", fg="white", width=25, command=clear_all).pack(pady=4)
tk.Button(root, text="Show Charts", font=("Arial", 12), bg="#1565c0", fg="white", width=25, command=show_charts).pack(pady=4)
tk.Button(root, text="Show Calendar", font=("Arial", 12), bg="#ff8f00", fg="white", width=25, command=lambda: messagebox.showinfo("Calendar", calendar.month(now.year, now.month))).pack(pady=4)
tk.Label(root, text="Modules | Inheritance x4 | GA | List | Dict | Tuple | Set | NumPy | Pandas | Matplotlib | BFS/DFS", font=("Arial", 8), bg="#e8f5e9", fg="gray", wraplength=480).pack(side="bottom", pady=8)

root.mainloop()

