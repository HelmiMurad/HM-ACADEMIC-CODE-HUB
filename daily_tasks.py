import json
import tkinter as tk
from tkinter import messagebox
from datetime import date
from pathlib import Path


DATA_FILE = Path.home() / ".daily_tasks.json"
today_key = date.today().isoformat()


def load_tasks():
    if not DATA_FILE.exists():
        return []

    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return data.get(today_key, [])
    except (json.JSONDecodeError, OSError):
        return []


def save_tasks():
    data = {}

    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            data = {}

    data[today_key] = tasks
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


tasks = load_tasks()

root = tk.Tk()
root.title("مدير المهام اليومية")
root.geometry("520x520")
root.resizable(False, False)


title = tk.Label(
    root,
    text="مهامي اليومية",
    font=("Arial", 20, "bold"),
)
title.pack(pady=(20, 5))

date_label = tk.Label(
    root,
    text=date.today().strftime("%Y-%m-%d"),
    font=("Arial", 11),
    fg="#64748b",
)
date_label.pack()

entry_frame = tk.Frame(root)
entry_frame.pack(fill="x", padx=30, pady=20)

task_entry = tk.Entry(entry_frame, font=("Arial", 12))
task_entry.pack(side="right", fill="x", expand=True, padx=(8, 0), ipady=5)


def refresh_tasks():
    for widget in task_list_frame.winfo_children():
        widget.destroy()

    completed_count = sum(task["completed"] for task in tasks)
    counter_label.config(
        text=f"{completed_count} من {len(tasks)} مكتملة"
        if tasks else "لا توجد مهام"
    )

    if not tasks:
        tk.Label(
            task_list_frame,
            text="أضف مهمتك الأولى وابدأ يومك!",
            font=("Arial", 11),
            fg="#94a3b8",
        ).pack(pady=30)
        return

    for index, task in enumerate(tasks):
        row = tk.Frame(task_list_frame)
        row.pack(fill="x", pady=4)

        completed = tk.BooleanVar(value=task["completed"])

        def toggle_task(selected_index=index, variable=None):
            tasks[selected_index]["completed"] = variable.get()
            save_tasks()
            refresh_tasks()

        checkbox = tk.Checkbutton(
            row,
            variable=completed,
            command=lambda i=index, v=completed: toggle_task(i, v),
        )
        checkbox.pack(side="right")

        task_label = tk.Label(
            row,
            text=task["text"],
            font=("Arial", 11),
            anchor="e",
            fg="#94a3b8" if task["completed"] else "#1f2937",
        )
        if task["completed"]:
            task_label.config(font=("Arial", 11, "overstrike"))
        task_label.pack(side="right", fill="x", expand=True, padx=8)

        def delete_task(selected_index=index):
            tasks.pop(selected_index)
            save_tasks()
            refresh_tasks()

        tk.Button(
            row,
            text="حذف",
            command=delete_task,
            fg="#dc2626",
            relief="flat",
            padx=8,
        ).pack(side="left")


def add_task(event=None):
    text = task_entry.get().strip()

    if not text:
        return

    tasks.append({
        "text": text,
        "completed": False,
    })
    task_entry.delete(0, tk.END)
    save_tasks()
    refresh_tasks()


add_button = tk.Button(
    entry_frame,
    text="إضافة",
    command=add_task,
    bg="#2563eb",
    fg="white",
    font=("Arial", 11),
    padx=12,
)
add_button.pack(side="left")
task_entry.bind("<Return>", add_task)

summary_frame = tk.Frame(root)
summary_frame.pack(fill="x", padx=30)

counter_label = tk.Label(
    summary_frame,
    text="",
    font=("Arial", 10),
    fg="#64748b",
)
counter_label.pack(side="right")

tk.Label(
    summary_frame,
    text="تُحفظ تلقائيًا",
    font=("Arial", 10),
    fg="#64748b",
).pack(side="left")

task_list_frame = tk.Frame(root)
task_list_frame.pack(fill="both", expand=True, padx=30, pady=10)

status_label = tk.Label(root, text="", font=("Arial", 9), fg="#16a34a")
status_label.pack(pady=(0, 10))

refresh_tasks()

root.mainloop()