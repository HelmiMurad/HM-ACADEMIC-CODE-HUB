import tkinter as tk
from tkinter import ttk, messagebox
import psutil
from algorithm import ResourceAnalyzer


class MonitorGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("نظام مراقبة موارد الحاسوب")
        self.root.geometry("760x580")

        self.analyzer = ResourceAnalyzer(window_size=5, warning_limit=70.0, critical_limit=85.0)
        self.is_running = False
        self.timer_id = None

        self._build_widgets()

    def _build_widgets(self):
        ttk.Label(
            self.root,
            text="نظام مراقبة موارد الحاسوب وتحليل الأداء",
            font=("Arial", 15, "bold"),
        ).pack(pady=10)

        # 1. التحكم بالمراقبة الحية
        live_box = ttk.LabelFrame(self.root, text="المراقبة الحية للجهاز", padding=10)
        live_box.pack(fill="x", padx=15, pady=5)

        ttk.Button(live_box, text="قراءة فورية", command=self.read_live).grid(row=0, column=0, padx=5)
        self.auto_btn = ttk.Button(live_box, text="تشغيل تلقائي", command=self.toggle_auto)
        self.auto_btn.grid(row=0, column=1, padx=5)
        ttk.Button(live_box, text="إعادة ضبط النافذة", command=self.reset_data).grid(row=0, column=2, padx=5)

        # 2. إدخال بيانات تجريبية
        input_box = ttk.LabelFrame(self.root, text="إدخال بيانات تجريبية (0 - 100)", padding=10)
        input_box.pack(fill="x", padx=15, pady=5)

        ttk.Label(input_box, text="CPU %:").grid(row=0, column=0, padx=4)
        self.cpu_entry = ttk.Entry(input_box, width=10)
        self.cpu_entry.insert(0, "80")
        self.cpu_entry.grid(row=0, column=1, padx=4)

        ttk.Label(input_box, text="RAM %:").grid(row=0, column=2, padx=4)
        self.ram_entry = ttk.Entry(input_box, width=10)
        self.ram_entry.insert(0, "75")
        self.ram_entry.grid(row=0, column=3, padx=4)

        ttk.Label(input_box, text="Disk %:").grid(row=0, column=4, padx=4)
        self.disk_entry = ttk.Entry(input_box, width=10)
        self.disk_entry.insert(0, "50")
        self.disk_entry.grid(row=0, column=5, padx=4)

        ttk.Button(input_box, text="تحليل البيانات", command=self.analyze_manual).grid(row=0, column=6, padx=10)

        # 3. عرض النتائج
        result_box = ttk.LabelFrame(self.root, text="النتائج والتحليل", padding=10)
        result_box.pack(fill="x", padx=15, pady=5)

        self.state_lbl = tk.StringVar(value="الحالة: بانتظار أول قراءة")
        self.avg_lbl = tk.StringVar(value="المتوسط المتحرك (CPU / RAM): -- / --")
        self.pressure_lbl = tk.StringVar(value="مؤشر الضغط: -- | عدد القراءات في النافذة: 0/5")
        self.advice_lbl = tk.StringVar(value="التوصية: --")

        ttk.Label(result_box, textvariable=self.state_lbl, font=("Arial", 12, "bold")).pack(anchor="w", pady=2)
        ttk.Label(result_box, textvariable=self.avg_lbl, font=("Arial", 11)).pack(anchor="w", pady=2)
        ttk.Label(result_box, textvariable=self.pressure_lbl, font=("Arial", 11)).pack(anchor="w", pady=2)
        ttk.Label(result_box, textvariable=self.advice_lbl, font=("Arial", 10)).pack(anchor="w", pady=2)

        # 4. سجل القراءات
        log_box = ttk.LabelFrame(self.root, text="سجل النتائج", padding=10)
        log_box.pack(fill="both", expand=True, padx=15, pady=5)

        self.log_area = tk.Text(log_box, height=11, state="disabled", wrap="word")
        self.log_area.pack(fill="both", expand=True)

    def _get_percent(self, text: str, name: str) -> float:
        value = float(text.strip())
        if not (0.0 <= value <= 100.0):
            raise ValueError(f"قيمة {name} يجب أن تكون بين 0 و 100.")
        return value

    def analyze_manual(self):
        try:
            cpu = self._get_percent(self.cpu_entry.get(), "CPU")
            ram = self._get_percent(self.ram_entry.get(), "RAM")
            disk = self._get_percent(self.disk_entry.get(), "Disk")
        except ValueError as e:
            messagebox.showerror("خطأ إدخال", str(e))
            return

        res = self.analyzer.analyze(cpu, ram, disk)
        self._show_result(res, "تجريبي")

    def read_live(self):
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage("/").percent
        res = self.analyzer.analyze(cpu, ram, disk)
        self._show_result(res, "مباشر")

    def toggle_auto(self):
        if not self.is_running:
            self.is_running = True
            self.auto_btn.config(text="إيقاف التلقائي")
            self._auto_step()
        else:
            self.is_running = False
            self.auto_btn.config(text="تشغيل تلقائي")
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
                self.timer_id = None

    def _auto_step(self):
        if not self.is_running:
            return
        self.read_live()
        self.timer_id = self.root.after(2000, self._auto_step)

    def reset_data(self):
        self.analyzer.reset()
        self.state_lbl.set("الحالة: تم تصفير النافذة")
        self.avg_lbl.set("المتوسط المتحرك (CPU / RAM): -- / --")
        self.pressure_lbl.set("مؤشر الضغط: -- | عدد القراءات في النافذة: 0/5")
        self.advice_lbl.set("التوصية: --")
        self._write_log("--- تم تصفير بيانات النافذة المنزلقة ---\n")

    def _show_result(self, res: dict, mode: str):
        spike_msg = " | تنبيه: قفزة مفاجئة في CPU" if res["sudden_spike"] else ""
        self.state_lbl.set(f"الحالة: {res['state']} ({mode}){spike_msg}")
        self.avg_lbl.set(
            f"الحالي: CPU={res['cpu']}% ، RAM={res['ram']}% ، Disk={res['disk']}% | "
            f"المتوسط: CPU={res['cpu_avg']}% ، RAM={res['ram_avg']}%"
        )
        self.pressure_lbl.set(
            f"مؤشر الضغط: {res['pressure_index']}% | النافذة: {res['samples_count']}/{self.analyzer.window_size}"
        )
        self.advice_lbl.set(f"التوصية: {res['advice']}")

        self._write_log(
            f"[{mode}] الحالة={res['state']} | CPU={res['cpu']}% (متوسط {res['cpu_avg']}%) | "
            f"RAM={res['ram']}% (متوسط {res['ram_avg']}%) | Disk={res['disk']}% | "
            f"الضغط={res['pressure_index']}%{spike_msg}\n"
        )

    def _write_log(self, text: str):
        self.log_area.config(state="normal")
        self.log_area.insert(tk.END, text)
        self.log_area.see(tk.END)
        self.log_area.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = MonitorGUI(root)
    root.mainloop()