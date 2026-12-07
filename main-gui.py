import tkinter as tk
from tkinter import messagebox, ttk

from knn_algorithm import DEFAULT_DATASET, NUTRIENT_KEYS, recommend_by_nutrient, register_nutrient


class VitaminRecommenderApp:
    def __init__(self, master: tk.Tk):
        self.master = master
        self.master.title("نظام عرض الفواكه والخضروات حسب الفيتامينات (KNN)")
        self.master.geometry("1180x660")
        self.master.resizable(False, False)

        self.dataset = [row.copy() for row in DEFAULT_DATASET]
        self.nutrient_keys = dict(NUTRIENT_KEYS)
        self._build_ui()
        self._rebuild_tree_columns()
        self.show_results()

    def _build_ui(self):
        title_label = tk.Label(
            self.master,
            text="نظام استعراض الفواكه والخضروات ونسب الفيتامينات والفوائد (KNN)",
            font=("Arial", 13, "bold"),
            pady=8,
        )
        title_label.pack()

        control_frame = tk.LabelFrame(
            self.master,
            text="اختر الفيتامين أو العنصر الغذائي المطلوب",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=6,
        )
        control_frame.pack(fill="x", padx=14, pady=3)

        tk.Label(control_frame, text="نوع الفيتامين:", font=("Arial", 9, "bold")).grid(
            row=0, column=0, padx=5, pady=3
        )

        self.nutrient_var = tk.StringVar(value="فيتامين A")
        self.nutrient_combo = ttk.Combobox(
            control_frame,
            textvariable=self.nutrient_var,
            values=list(self.nutrient_keys.keys()),
            state="readonly",
            width=18,
            font=("Arial", 9),
        )
        self.nutrient_combo.grid(row=0, column=1, padx=5, pady=3)

        tk.Label(control_frame, text="عدد الجيران (K):", font=("Arial", 9, "bold")).grid(
            row=0, column=2, padx=5, pady=3
        )

        self.k_var = tk.StringVar(value="3")
        self.k_spinbox = tk.Spinbox(
            control_frame,
            from_=1,
            to=len(self.dataset),
            textvariable=self.k_var,
            width=6,
            font=("Arial", 9),
        )
        self.k_spinbox.grid(row=0, column=3, padx=5, pady=3)

        show_btn = tk.Button(
            control_frame,
            text="عرض الأصناف",
            font=("Arial", 9, "bold"),
            bg="#1f6feb",
            fg="white",
            padx=12,
            command=self.show_results,
        )
        show_btn.grid(row=0, column=4, padx=8, pady=3)

        add_nutrient_frame = tk.LabelFrame(
            self.master,
            text="إضافة فيتامين أو معدن جديد من الواجهة",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=6,
        )
        add_nutrient_frame.pack(fill="x", padx=14, pady=3)

        tk.Label(add_nutrient_frame, text="اسم العنصر:", font=("Arial", 9, "bold")).grid(
            row=0, column=0, padx=4, pady=3
        )
        self.new_nutrient_entry = tk.Entry(add_nutrient_frame, width=18, font=("Arial", 9))
        self.new_nutrient_entry.grid(row=0, column=1, padx=4, pady=3)

        tk.Label(add_nutrient_frame, text="نسبة افتراضية %:", font=("Arial", 9, "bold")).grid(
            row=0, column=2, padx=4, pady=3
        )
        self.default_val_entry = tk.Entry(add_nutrient_frame, width=8, font=("Arial", 9))
        self.default_val_entry.grid(row=0, column=3, padx=4, pady=3)
        self.default_val_entry.insert(0, "0")

        add_nutrient_btn = tk.Button(
            add_nutrient_frame,
            text="إضافة عنصر",
            font=("Arial", 9, "bold"),
            bg="#8250df",
            fg="white",
            padx=12,
            command=self.add_nutrient,
        )
        add_nutrient_btn.grid(row=0, column=4, padx=8, pady=3)

        add_item_frame = tk.LabelFrame(
            self.master,
            text="إضافة فاكهة أو خضار جديدة",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=6,
        )
        add_item_frame.pack(fill="x", padx=14, pady=3)

        tk.Label(add_item_frame, text="الصنف:", font=("Arial", 9, "bold")).grid(row=0, column=0, padx=3)
        self.label_entry = tk.Entry(add_item_frame, width=12, font=("Arial", 9))
        self.label_entry.grid(row=0, column=1, padx=3)

        tk.Label(add_item_frame, text="النوع:", font=("Arial", 9, "bold")).grid(row=0, column=2, padx=3)
        self.category_var = tk.StringVar(value="فواكه")
        self.category_combo = ttk.Combobox(
            add_item_frame,
            textvariable=self.category_var,
            values=["فواكه", "خضروات"],
            state="readonly",
            width=9,
            font=("Arial", 9),
        )
        self.category_combo.grid(row=0, column=3, padx=3)

        tk.Label(add_item_frame, text="A:", font=("Arial", 9, "bold")).grid(row=0, column=4, padx=2)
        self.vit_a_entry = tk.Entry(add_item_frame, width=5, font=("Arial", 9))
        self.vit_a_entry.grid(row=0, column=5, padx=2)

        tk.Label(add_item_frame, text="C:", font=("Arial", 9, "bold")).grid(row=0, column=6, padx=2)
        self.vit_c_entry = tk.Entry(add_item_frame, width=5, font=("Arial", 9))
        self.vit_c_entry.grid(row=0, column=7, padx=2)

        tk.Label(add_item_frame, text="D:", font=("Arial", 9, "bold")).grid(row=0, column=8, padx=2)
        self.vit_d_entry = tk.Entry(add_item_frame, width=5, font=("Arial", 9))
        self.vit_d_entry.grid(row=0, column=9, padx=2)

        tk.Label(add_item_frame, text="كالسيوم:", font=("Arial", 9, "bold")).grid(row=0, column=10, padx=2)
        self.calcium_entry = tk.Entry(add_item_frame, width=5, font=("Arial", 9))
        self.calcium_entry.grid(row=0, column=11, padx=2)

        tk.Label(add_item_frame, text="حديد:", font=("Arial", 9, "bold")).grid(row=0, column=12, padx=2)
        self.iron_entry = tk.Entry(add_item_frame, width=5, font=("Arial", 9))
        self.iron_entry.grid(row=0, column=13, padx=2)

        tk.Label(add_item_frame, text="الفائدة:", font=("Arial", 9, "bold")).grid(row=0, column=14, padx=3)
        self.benefit_entry = tk.Entry(add_item_frame, width=20, font=("Arial", 9))
        self.benefit_entry.grid(row=0, column=15, padx=3)

        add_btn = tk.Button(
            add_item_frame,
            text="إضافة صنف",
            font=("Arial", 9, "bold"),
            bg="#2da44e",
            fg="white",
            padx=10,
            command=self.add_item,
        )
        add_btn.grid(row=0, column=16, padx=6)

        self.summary_label = tk.Label(
            self.master,
            text="",
            font=("Arial", 10, "bold"),
            fg="#0969da",
            pady=4,
        )
        self.summary_label.pack()

        table_container = tk.Frame(self.master)
        table_container.pack(fill="both", expand=True, padx=14, pady=(2, 12))

        x_scroll = ttk.Scrollbar(table_container, orient="horizontal")
        x_scroll.pack(side="bottom", fill="x")

        self.tree = ttk.Treeview(
            table_container,
            show="headings",
            height=13,
            xscrollcommand=x_scroll.set,
        )
        x_scroll.config(command=self.tree.xview)
        self.tree.pack(fill="both", expand=True)

    def _rebuild_tree_columns(self):
        dynamic_cols = list(self.nutrient_keys.keys())
        columns = ["rank", "label", "category"] + dynamic_cols + ["distance", "benefit"]
        self.tree.config(columns=columns)

        self.tree.heading("rank", text="الترتيب")
        self.tree.heading("label", text="الصنف")
        self.tree.heading("category", text="النوع")
        for n_name in dynamic_cols:
            self.tree.heading(n_name, text=f"{n_name} %")
        self.tree.heading("distance", text="قرب KNN")
        self.tree.heading("benefit", text="الفائدة للجسم")

        self.tree.column("rank", anchor="center", width=55)
        self.tree.column("label", anchor="center", width=130)
        self.tree.column("category", anchor="center", width=75)
        for n_name in dynamic_cols:
            self.tree.column(n_name, anchor="center", width=95)
        self.tree.column("distance", anchor="center", width=75)
        self.tree.column("benefit", anchor="e", width=310)

    def add_nutrient(self):
        try:
            name = self.new_nutrient_entry.get().strip()
            default_val = float(self.default_val_entry.get().strip())

            register_nutrient(self.dataset, self.nutrient_keys, name, default_val)
            self.nutrient_combo.config(values=list(self.nutrient_keys.keys()))
            self._rebuild_tree_columns()
            self.new_nutrient_entry.delete(0, tk.END)
            self.default_val_entry.delete(0, tk.END)
            self.default_val_entry.insert(0, "0")
            self.show_results()
            messagebox.showinfo("تمت الإضافة", "تمت إضافة العنصر الغذائي وتحديث الجدول.")
        except ValueError as err:
            messagebox.showerror("خطأ", str(err))

    def add_item(self):
        try:
            label = self.label_entry.get().strip()
            category = self.category_var.get().strip()
            vit_a = float(self.vit_a_entry.get().strip())
            vit_c = float(self.vit_c_entry.get().strip())
            vit_d = float(self.vit_d_entry.get().strip())
            calcium = float(self.calcium_entry.get().strip())
            iron = float(self.iron_entry.get().strip())
            benefit = self.benefit_entry.get().strip()

            if not label or not benefit:
                raise ValueError("Please enter both item name and benefit.")

            new_row = {
                "label": label,
                "category": category,
                "vitamin_a": vit_a,
                "vitamin_c": vit_c,
                "vitamin_d": vit_d,
                "calcium": calcium,
                "iron": iron,
                "benefit": benefit,
            }
            for key in self.nutrient_keys.values():
                new_row.setdefault(key, 0.0)

            self.dataset.append(new_row)
            self.k_spinbox.config(to=len(self.dataset))

            for entry in (
                self.label_entry,
                self.vit_a_entry,
                self.vit_c_entry,
                self.vit_d_entry,
                self.calcium_entry,
                self.iron_entry,
                self.benefit_entry,
            ):
                entry.delete(0, tk.END)

            self.show_results()
            messagebox.showinfo("تمت الإضافة", "تمت إضافة الصنف وتحديث الترتيب.")
        except ValueError as err:
            messagebox.showerror("خطأ", str(err))

    def show_results(self):
        try:
            nutrient_name = self.nutrient_var.get().strip()
            k = int(self.k_var.get().strip())

            result = recommend_by_nutrient(
                self.dataset,
                nutrient_name,
                k=k,
                nutrient_keys=self.nutrient_keys,
            )
            self.summary_label.config(
                text=(
                    f"العنصر المختار: {result['nutrient_name']}  |  "
                    f"الأعلى: {result['top_item']}  |  "
                    f"الفئة الغالبة حسب KNN: {result['dominant_category']}"
                )
            )

            for row in self.tree.get_children():
                self.tree.delete(row)

            for idx, item in enumerate(result["ranked_items"], start=1):
                nutrient_values = [
                    f"{item.get(key, 0.0)}%" for key in self.nutrient_keys.values()
                ]
                row_values = (
                    [idx, item["label"], item["category"]]
                    + nutrient_values
                    + [item["distance"], item["benefit"]]
                )
                self.tree.insert("", "end", values=row_values)
        except ValueError as err:
            messagebox.showerror("خطأ", str(err))


if __name__ == "__main__":
    root = tk.Tk()
    app = VitaminRecommenderApp(root)
    root.mainloop()