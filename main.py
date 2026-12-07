import tkinter as tk
from tkinter import ttk, messagebox

def analyze_account():
    try:
        username = username_var.get().strip()
        followers = int(followers_var.get())
        following = int(following_var.get())
        posts = int(posts_var.get())
        age = int(age_var.get())
        photo = photo_var.get()
        bio = bio_var.get()

        if not username:
            messagebox.showwarning("تنبيه", "أدخل اسم المستخدم")
            return
        if min(followers, following, posts, age) < 0:
            messagebox.showwarning("تنبيه", "لا تدخل أرقاماً سالبة")
            return

        score = 0
        reasons = []

        if followers < 10:
            score += 15
            reasons.append("عدد المتابعين قليل")
        if following > 1000:
            score += 20
            reasons.append("يتابع عدداً كبيراً من الحسابات")
        if following > followers * 10 and following > 100:
            score += 20
            reasons.append("فرق كبير بين المتابعين والمتابَعين")
        if posts == 0:
            score += 15
            reasons.append("لا توجد منشورات")
        if age < 30:
            score += 15
            reasons.append("الحساب حديث الإنشاء")
        if photo == "لا":
            score += 10
            reasons.append("لا توجد صورة شخصية")
        if bio == "لا":
            score += 5
            reasons.append("لا توجد نبذة تعريفية")

        score = min(score, 100)

        if score >= 60:
            status = "حساب وهمي محتمل"
            color = "#b42318"
        elif score >= 35:
            status = "حساب مشبوه"
            color = "#b7791f"
        else:
            status = "حساب منخفض الخطورة"
            color = "#16804a"

        details = "\n".join("• " + item for item in reasons) if reasons else "لا توجد مؤشرات اشتباه واضحة"
        result_var.set(
            f"اسم الحساب: {username}\n"
            f"نسبة الاشتباه: {score}%\n"
            f"التصنيف: {status}\n\n"
            f"أسباب الاشتباه:\n{details}\n\n"
            "ملاحظة: النتيجة تقديرية وليست إثباتاً قاطعاً."
        )
        status_label.config(foreground=color)

    except ValueError:
        messagebox.showerror("خطأ في البيانات", "أدخل أرقاماً صحيحة في خانات الأعداد.")

def clear_fields():
    username_var.set("")
    followers_var.set("")
    following_var.set("")
    posts_var.set("")
    age_var.set("")
    photo_var.set("نعم")
    bio_var.set("نعم")
    result_var.set("أدخل بيانات الحساب ثم اضغط «تحليل الحساب» لعرض النتيجة.")
    status_label.config(foreground="#243b53")

root = tk.Tk()
root.title("نظام اكتشاف الحسابات الوهمية")
root.geometry("760x690")
root.minsize(700, 620)
root.configure(bg="#f2f5f9")

style = ttk.Style()
style.theme_use("clam")
style.configure("TLabel", background="#f2f5f9", font=("Arial", 11))
style.configure("TButton", font=("Arial", 11, "bold"), padding=9)
style.configure("TEntry", padding=7, font=("Arial", 11))
style.configure("TCombobox", padding=6, font=("Arial", 11))

username_var = tk.StringVar()
followers_var = tk.StringVar()
following_var = tk.StringVar()
posts_var = tk.StringVar()
age_var = tk.StringVar()
photo_var = tk.StringVar(value="نعم")
bio_var = tk.StringVar(value="نعم")
result_var = tk.StringVar(value="أدخل بيانات الحساب ثم اضغط «تحليل الحساب» لعرض النتيجة.")

header = tk.Frame(root, bg="#173b65", padx=20, pady=18)
header.pack(fill="x")
tk.Label(header, text="نظام اكتشاف الحسابات الوهمية", bg="#173b65", fg="white",
         font=("Arial", 20, "bold")).pack()
tk.Label(header, text="Fake Account Detection System", bg="#173b65", fg="#dce8f5",
         font=("Arial", 10)).pack(pady=(5, 0))

content = tk.Frame(root, bg="#f2f5f9", padx=24, pady=18)
content.pack(fill="both", expand=True)

form = tk.LabelFrame(content, text=" بيانات الحساب ", bg="#f2f5f9", fg="#173b65",
                     font=("Arial", 12, "bold"), padx=16, pady=12)
form.pack(fill="x")

def add_entry(row, label, variable):
    tk.Label(form, text=label, bg="#f2f5f9", font=("Arial", 11)).grid(
        row=row, column=1, sticky="e", padx=8, pady=7)
    entry = ttk.Entry(form, textvariable=variable, justify="right", width=32)
    entry.grid(row=row, column=0, sticky="ew", padx=8, pady=7)
    return entry

form.columnconfigure(0, weight=1)
add_entry(0, "اسم المستخدم", username_var)
add_entry(1, "عدد المتابعين", followers_var)
add_entry(2, "عدد الحسابات التي يتابعها", following_var)
add_entry(3, "عدد المنشورات", posts_var)
add_entry(4, "عمر الحساب بالأيام", age_var)

tk.Label(form, text="هل توجد صورة شخصية؟", bg="#f2f5f9", font=("Arial", 11)).grid(
    row=5, column=1, sticky="e", padx=8, pady=7)
ttk.Combobox(form, textvariable=photo_var, values=["نعم", "لا"], state="readonly",
             justify="right", width=29).grid(row=5, column=0, sticky="ew", padx=8, pady=7)

tk.Label(form, text="هل توجد نبذة تعريفية؟", bg="#f2f5f9", font=("Arial", 11)).grid(
    row=6, column=1, sticky="e", padx=8, pady=7)
ttk.Combobox(form, textvariable=bio_var, values=["نعم", "لا"], state="readonly",
             justify="right", width=29).grid(row=6, column=0, sticky="ew", padx=8, pady=7)

buttons = tk.Frame(content, bg="#f2f5f9")
buttons.pack(fill="x", pady=14)
ttk.Button(buttons, text="تحليل الحساب", command=analyze_account).pack(side="right", padx=6)
ttk.Button(buttons, text="مسح البيانات", command=clear_fields).pack(side="right", padx=6)

result_frame = tk.LabelFrame(content, text=" نتيجة التحليل ", bg="#f2f5f9", fg="#173b65",
                             font=("Arial", 12, "bold"), padx=14, pady=12)
result_frame.pack(fill="both", expand=True)
status_label = tk.Label(result_frame, textvariable=result_var, bg="#f2f5f9",
                        fg="#243b53", font=("Arial", 12), justify="right",
                        anchor="ne", wraplength=650)
status_label.pack(fill="both", expand=True)

tk.Label(root, text="هذا النظام تعليمي ويعتمد على مؤشرات تقديرية، ولا يثبت أن الحساب وهمي.",
         bg="#e3eaf2", fg="#40566f", font=("Arial", 9), pady=8).pack(fill="x")

root.mainloop()
