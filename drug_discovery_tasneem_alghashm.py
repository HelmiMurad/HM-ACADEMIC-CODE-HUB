import tkinter as tk
from tkinter import ttk, messagebox


class DrugCandidate:
    def __init__(self, drug_id, name, disease, efficacy, toxicity):
        self.drug_id, self.name, self.disease = int(drug_id), name, disease
        self.efficacy, self.toxicity = float(efficacy), float(toxicity)
        self.priority = round(max(0.0, self.efficacy - self.toxicity * 3.5), 2)


def linear_filter(items, disease, max_tox=6.0):
    d, m = disease.strip().lower(), float(max_tox)
    return [x for x in items if x.disease.strip().lower() == d and x.toxicity <= m]


def merge_sort_priority(items):
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left, right = merge_sort_priority(items[:mid]), merge_sort_priority(items[mid:])
    res, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i].priority >= right[j].priority:
            res.append(left[i]); i += 1
        else:
            res.append(right[j]); j += 1
    return res + left[i:] + right[j:]


def binary_search_id(sorted_items, target_id):
    lo, hi = 0, len(sorted_items) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if sorted_items[mid].drug_id == target_id:
            return sorted_items[mid]
        if sorted_items[mid].drug_id < target_id:
            lo = mid + 1
        else:
            hi = mid - 1
    return None


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("New Drug Discovery System - Tasneem Al-Ghashm")
        self.root.geometry("840x560")
        self.root.configure(bg="#F7F4EE")

        self.data = [
            DrugCandidate(204, "NeuroGuard-1", "Alzheimer", 88.0, 2.0),
            DrugCandidate(201, "CuraVir-X", "Viral Infection", 91.5, 1.5),
            DrugCandidate(207, "OncoClear-9", "Cancer", 86.0, 7.5),
            DrugCandidate(202, "NeuroCalm-4", "Alzheimer", 82.0, 2.5),
            DrugCandidate(205, "CardioEase-2", "Hypertension", 89.0, 1.0),
            DrugCandidate(203, "NeuroShield-8", "Alzheimer", 92.0, 3.0),
            DrugCandidate(206, "CuraVir-Pro", "Viral Infection", 85.0, 2.0),
        ]
        self.filtered = []
        self.build()
        self.show(self.data)

    def build(self):
        hdr = tk.Frame(self.root, bg="#3B4D61", pady=10)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Drug Discovery System — تسنيم الغشم", fg="white", bg="#3B4D61", font=("Arial", 14, "bold")).pack()

        top = tk.Frame(self.root, bg="#F7F4EE", padx=12, pady=10)
        top.pack(fill="x")
        tk.Label(top, text="Disease:", bg="#F7F4EE").grid(row=0, column=0)
        self.e_dis = tk.Entry(top, width=16); self.e_dis.insert(0, "Alzheimer"); self.e_dis.grid(row=0, column=1, padx=4)
        tk.Label(top, text="Max Tox:", bg="#F7F4EE").grid(row=0, column=2)
        self.e_tox = tk.Entry(top, width=7); self.e_tox.insert(0, "6.0"); self.e_tox.grid(row=0, column=3, padx=4)
        tk.Label(top, text="ID:", bg="#F7F4EE").grid(row=0, column=4)
        self.e_id = tk.Entry(top, width=8); self.e_id.insert(0, "205"); self.e_id.grid(row=0, column=5, padx=4)

        btns = tk.Frame(self.root, bg="#F7F4EE", padx=12)
        btns.pack(fill="x")
        for txt, col, cmd in [
            ("All", "#6C7A89", self.on_all),
            ("Linear Filter O(n)", "#2E7D6B", self.on_filter),
            ("Merge Sort O(n log n)", "#2C5E8A", self.on_sort),
            ("Binary Search O(log n)", "#9A5B13", self.on_search),
        ]:
            tk.Button(btns, text=txt, bg=col, fg="white", font=("Arial", 9, "bold"), padx=8, pady=4, command=cmd).pack(side="left", padx=3)

        cols = ("id", "name", "disease", "efficacy", "toxicity", "priority")
        self.tree = ttk.Treeview(self.root, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=12, pady=8)

        self.status = tk.Label(self.root, text="Ready", bg="#EAE4D9", anchor="w", padx=10, pady=6)
        self.status.pack(fill="x", side="bottom")

    def show(self, items):
        self.tree.delete(*self.tree.get_children())
        for x in items:
            self.tree.insert("", "end", values=(x.drug_id, x.name, x.disease, x.efficacy, x.toxicity, x.priority))

    def on_all(self):
        self.filtered = []
        self.show(self.data)
        self.status.config(text=f"Showing all {len(self.data)} candidates.")

    def on_filter(self):
        try:
            self.filtered = linear_filter(self.data, self.e_dis.get(), self.e_tox.get())
        except ValueError:
            return messagebox.showerror("Error", "Invalid Max Toxicity value.")
        self.show(self.filtered)
        self.status.config(text=f"Linear Filter O(n): {len(self.filtered)} safe matches.")

    def on_sort(self):
        ranked = merge_sort_priority(self.filtered or self.data)
        self.show(ranked)
        top = f" | Top: {ranked[0].name} ({ranked[0].priority})" if ranked else ""
        self.status.config(text=f"Merge Sort O(n log n): {len(ranked)} sorted{top}.")

    def on_search(self):
        try:
            tid = int(self.e_id.get().strip())
        except ValueError:
            return messagebox.showerror("Error", "Invalid ID.")
        found = binary_search_id(sorted(self.data, key=lambda x: x.drug_id), tid)
        if found:
            self.show([found])
            self.status.config(text=f"Binary Search O(log n): Found [{found.drug_id}] {found.name} (Priority: {found.priority}).")
        else:
            self.status.config(text=f"Binary Search O(log n): ID {tid} not found.")
            messagebox.showwarning("Not Found", f"No drug with ID {tid}.")


if __name__ == "__main__":
    App(tk.Tk()).root.mainloop()

