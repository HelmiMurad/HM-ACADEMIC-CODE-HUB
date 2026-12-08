import csv
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

# يُحفظ ملف المصروفات بجانب هذا البرنامج
FILE_PATH = Path(__file__).with_name("expenses.csv")
expenses = []


def load_expenses():
    """تحميل المصروفات المحفوظة من ملف CSV."""
    if not FILE_PATH.exists():
        return

    try:
        with FILE_PATH.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                expenses.append({
                    "date": row["date"],
                    "name": row["name"],
                    "category": row["category"],
                    "amount": float(row["amount"]),
                })
    except (OSError, KeyError, ValueError):
        messagebox.showwarning(
            "تنبيه",
            "تعذّر قراءة ملف المصروفات. يمكنك متابعة استخدام البرنامج."
        )


def save_expenses():
    """حفظ المصروفات في ملف CSV."""
    with FILE_PATH.open("w", encoding="utf-8-sig", newline="") as file:
        fieldnames = ["date", "name", "category", "amount"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(expenses)


def refresh_table():
    """تحديث جدول المصروفات والمجموع."""
    for item in table.get_children():
        table.delete(item)

    for index, expense in enumerate(expenses):
        table.insert(
            "",
            "end",
            iid=str(index),
            values=(
                expense["date"],
                expense["name"],
                expense["category"],
                f'{expense["amount"]:.2f}',
            ),
        )

    total = sum(expense["amount"] for expense in expenses)
    total_label.config(text=f"مجموع المصروفات: {total:.2f}")


def add_expense():
    name = name_entry.get().strip()
    category = category_entry.get().strip()
    amount_text = amount_entry.get().strip().replace(",", ".")

    if not name or not category or not amount_text:
        messagebox.showerror("خطأ", "يرجى تعبئة جميع الحقول.")
        return

    try:
        amount = float(amount_text)
        if amount <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("خطأ", "أدخل مبلغًا صحيحًا أكبر من صفر.")
        return

    expenses.append({
        "date": datetime.now().strftime("%Y-%m-%d"),
        "name": name,
        "category": category,
        "amount": amount,
    })

    try:
        save_expenses()
    except OSError:
        messagebox.showerror("خطأ", "تعذّر حفظ المصروفات في الملف.")
        return

    name_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)
    refresh_table()


def delete_expense():
    selected_items = table.selection()

    if not selected_items:
        messagebox.showinfo("تنبيه", "اختر مصروفًا من الجدول أولًا.")
        return

    # نحذف العناصر من الأكبر إلى الأصغر حتى لا تتغير فهارس العناصر الباقية
    selected_indexes = sorted(
        (int(item) for item in selected_items),
        reverse=True,
    )

    for index in selected_indexes:
        del expenses[index]

    try:
        save_expenses()
    except OSError:
        messagebox.showerror("خطأ", "تعذّر حفظ التغييرات في الملف.")

    refresh_table()


# إعداد النافذة
root = tk.Tk()
root.title("متابعة المصروفات اليومية")
root.geometry("650x500")
root.minsize(550, 400)

# حقول إدخال مصروف جديد
form = ttk.LabelFrame(root, text="إضافة مصروف")
form.pack(fill="x", padx=12, pady=10)

ttk.Label(form, text="اسم المصروف:").grid(
    row=0, column=0, padx=6, pady=8, sticky="e"
)
name_entry = ttk.Entry(form, width=20)
name_entry.grid(row=0, column=1, padx=6, pady=8)

ttk.Label(form, text="التصنيف:").grid(
    row=0, column=2, padx=6, pady=8, sticky="e"
)
category_entry = ttk.Entry(form, width=18)
category_entry.grid(row=0, column=3, padx=6, pady=8)

ttk.Label(form, text="المبلغ:").grid(
    row=1, column=0, padx=6, pady=8, sticky="e"
)
amount_entry = ttk.Entry(form, width=20)
amount_entry.grid(row=1, column=1, padx=6, pady=8)

add_button = ttk.Button(form, text="إضافة المصروف", command=add_expense)
add_button.grid(row=1, column=3, padx=6, pady=8)

# جدول المصروفات
table_frame = ttk.Frame(root)
table_frame.pack(fill="both", expand=True, padx=12, pady=8)

columns = ("date", "name", "category", "amount")
table = ttk.Treeview(table_frame, columns=columns, show="headings")

table.heading("date", text="التاريخ")
table.heading("name", text="المصروف")
table.heading("category", text="التصنيف")
table.heading("amount", text="المبلغ")

table.column("date", width=110, anchor="center")
table.column("name", width=180, anchor="center")
table.column("category", width=140, anchor="center")
table.column("amount", width=100, anchor="center")

table.pack(fill="both", expand=True)

# المجموع وزر الحذف
bottom_frame = ttk.Frame(root)
bottom_frame.pack(fill="x", padx=12, pady=10)

total_label = ttk.Label(bottom_frame, text="مجموع المصروفات: 0.00")
total_label.pack(side="right", padx=8)

delete_button = ttk.Button(
    bottom_frame,
    text="حذف المصروف المحدد",
    command=delete_expense,
)
delete_button.pack(side="left", padx=8)

load_expenses()
refresh_table()

root.mainloop()