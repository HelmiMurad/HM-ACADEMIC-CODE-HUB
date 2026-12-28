import tkinter as tk
from tkinter import ttk, messagebox
from analyzers import NeuroDiagnosticSystem

try:
    from data_handler import NORMAL_RANGES
except Exception:
    NORMAL_RANGES = {
        "jitter": (0.0, 0.0104),
        "shimmer": (0.0, 0.0381),
        "hnr": (20.0, 40.0),
        "speech_rate": (120.0, 220.0),
    }


class VoiceNeuroApp:
    BG_MAIN = "#F4F7FA"
    CARD_BG = "#FFFFFF"
    NAVY = "#0F3D5E"
    NAVY_HOVER = "#18537E"
    TEXT_DARK = "#1E293B"
    TEXT_MUTED = "#5A6B7C"
    BORDER_LIGHT = "#D6E0EA"

    COLOR_NORMAL = "#1E7E34"
    COLOR_MODERATE = "#C26D00"
    COLOR_HIGH = "#B71C1C"

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Voice Neuro Indicators - نظام تحليل المؤشرات العصبية الصوتية")
        self.root.geometry("780x580")
        self.root.minsize(700, 520)
        self.root.configure(bg=self.BG_MAIN)

        self._setup_styles()
        self._build_ui()

    def _setup_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure("App.TFrame", background=self.BG_MAIN)
        style.configure("Card.TFrame", background=self.CARD_BG)
        style.configure(
            "Card.TLabelframe",
            background=self.CARD_BG,
            bordercolor=self.BORDER_LIGHT,
            relief="solid",
            borderwidth=1,
        )
        style.configure(
            "Card.TLabelframe.Label",
            background=self.CARD_BG,
            foreground=self.NAVY,
            font=("Arial", 10, "bold"),
        )

        style.configure("Title.TLabel", background=self.NAVY, foreground="#FFFFFF", font=("Arial", 14, "bold"))
        style.configure("SubTitle.TLabel", background=self.NAVY, foreground="#DCE8F2", font=("Arial", 9))
        style.configure("Field.TLabel", background=self.CARD_BG, foreground=self.TEXT_DARK, font=("Arial", 9))
        style.configure("Info.TLabel", background=self.CARD_BG, foreground=self.TEXT_DARK, font=("Arial", 10))
        style.configure("Legend.TLabel", background=self.BG_MAIN, foreground=self.TEXT_MUTED, font=("Arial", 9))

        style.configure(
            "Primary.TButton",
            background=self.NAVY,
            foreground="#FFFFFF",
            font=("Arial", 10, "bold"),
            padding=(10, 6),
            borderwidth=0,
        )
        style.map(
            "Primary.TButton",
            background=[("active", self.NAVY_HOVER), ("pressed", self.NAVY)],
        )

        style.configure(
            "Secondary.TButton",
            background="#E6EEF5",
            foreground=self.NAVY,
            font=("Arial", 9, "bold"),
            padding=(8, 6),
            borderwidth=0,
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#D5E2EE")],
        )

        style.configure("TNotebook", background=self.BG_MAIN, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background="#E2E9F0",
            foreground=self.TEXT_DARK,
            font=("Arial", 10, "bold"),
            padding=(12, 6),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.NAVY)],
            foreground=[("selected", "#FFFFFF")],
        )

        style.configure(
            "Treeview",
            background=self.CARD_BG,
            foreground=self.TEXT_DARK,
            fieldbackground=self.CARD_BG,
            rowheight=24,
            font=("Arial", 9),
        )
        style.configure(
            "Treeview.Heading",
            background="#E8EFF5",
            foreground=self.NAVY,
            font=("Arial", 9, "bold"),
        )
        style.map("Treeview", background=[("selected", "#D8E8F8")], foreground=[("selected", self.TEXT_DARK)])

    def _status_color(self, status_text: str) -> str:
        lowered = status_text.lower()
        if "high" in lowered:
            return self.COLOR_HIGH
        if "moderate" in lowered:
            return self.COLOR_MODERATE
        return self.COLOR_NORMAL

    def _build_ui(self):
        header_banner = tk.Frame(self.root, bg=self.NAVY, padx=18, pady=12)
        header_banner.pack(fill="x")

        ttk.Label(
            header_banner,
            text="Voice Neuro Indicators — لوحة التحليل والتشخيص الصوتي",
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            header_banner,
            text="أخضر: طبيعي  |  برتقالي: مؤشرات متوسطة تحتاج متابعة  |  أحمر: خطورة عالية",
            style="SubTitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=14, pady=(10, 6))

        self.tab_analyze = ttk.Frame(notebook, style="App.TFrame", padding=10)
        self.tab_ranges = ttk.Frame(notebook, style="App.TFrame", padding=10)

        notebook.add(self.tab_analyze, text="تحليل حالة جديدة والسجل")
        notebook.add(self.tab_ranges, text="الحدود الطبيعية للمؤشرات")

        self._build_analyze_tab()
        self._build_ranges_tab()

        footer = ttk.Frame(self.root, style="App.TFrame", padding=(16, 0, 16, 10))
        footer.pack(fill="x")
        ttk.Label(
            footer,
            text="دليل الألوان: Normal = أخضر  •  Moderate = برتقالي  •  High Risk = أحمر",
            style="Legend.TLabel",
        ).pack(anchor="w")

    def _build_analyze_tab(self):
        main_pane = ttk.PanedWindow(self.tab_analyze, orient="horizontal")
        main_pane.pack(fill="both", expand=True)

        left_card = ttk.Labelframe(main_pane, text="بيانات المريض والمؤشرات", style="Card.TLabelframe", padding=12)
        right_card = ttk.Labelframe(main_pane, text="نتيجة التحليل الحالية", style="Card.TLabelframe", padding=12)
        main_pane.add(left_card, weight=1)
        main_pane.add(right_card, weight=1)

        fields_spec = [
            ("معرّف المريض (Patient ID):", "1", "patient_id"),
            ("اسم المريض (Patient Name):", "Patient A", "patient_name"),
            ("قيمة Jitter:", "0.015", "jitter"),
            ("قيمة Shimmer:", "0.025", "shimmer"),
            ("قيمة HNR:", "21.0", "hnr"),
            ("معدل الكلام (Speech Rate):", "145.0", "speech_rate"),
            ("انحراف الإشارة (Signal STD):", "0.15", "signal_std"),
            ("عامل العمر (Age Factor):", "1.0", "age_factor"),
        ]

        self.inputs = {}
        for label_txt, default_val, key in fields_spec:
            row = ttk.Frame(left_card, style="Card.TFrame")
            row.pack(fill="x", pady=3)
            ttk.Label(row, text=label_txt, style="Field.TLabel", width=25).pack(side="left")
            ent = tk.Entry(
                row,
                width=18,
                bg="#F9FBFD",
                fg=self.TEXT_DARK,
                insertbackground=self.NAVY,
                relief="solid",
                bd=1,
            )
            ent.insert(0, default_val)
            ent.pack(side="right", fill="x", expand=True)
            self.inputs[key] = ent

        btn_row = ttk.Frame(left_card, style="Card.TFrame")
        btn_row.pack(fill="x", pady=(10, 0))

        ttk.Button(
            btn_row,
            text="تشغيل التحليل",
            style="Primary.TButton",
            command=self.run_analysis,
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        ttk.Button(
            btn_row,
            text="تفريغ الحقول",
            style="Secondary.TButton",
            command=self.clear_inputs,
        ).pack(side="right")

        self.lbl_status_badge = tk.Label(
            right_card,
            text="في انتظار إدخال البيانات وتشغيل التحليل",
            bg=self.CARD_BG,
            fg=self.NAVY,
            font=("Arial", 10, "bold"),
            justify="left",
            wraplength=310,
            anchor="w",
        )
        self.lbl_status_badge.pack(fill="x", anchor="w", pady=(0, 6))

        self.lbl_risk_score = tk.Label(
            right_card,
            text="درجة الخطورة (Risk Score): —",
            bg=self.CARD_BG,
            fg=self.TEXT_DARK,
            font=("Arial", 10, "bold"),
            anchor="w",
        )
        self.lbl_risk_score.pack(fill="x", anchor="w", pady=2)

        self.lbl_indicators = ttk.Label(
            right_card,
            text="المؤشرات المكتشفة: —",
            style="Info.TLabel",
            wraplength=310,
        )
        self.lbl_indicators.pack(fill="x", anchor="w", pady=2)

        ttk.Separator(right_card, orient="horizontal").pack(fill="x", pady=8)
        ttk.Label(right_card, text="ملخص التقرير:", style="Field.TLabel").pack(anchor="w")

        self.txt_summary = tk.Text(
            right_card,
            height=6,
            width=34,
            wrap="word",
            state="disabled",
            bg="#F8FAFC",
            fg=self.TEXT_DARK,
            relief="solid",
            bd=1,
            padx=6,
            pady=6,
        )
        self.txt_summary.pack(fill="both", expand=True, pady=(4, 0))

        history_box = ttk.Labelframe(
            self.tab_analyze,
            text="سجل الحالات المحللة خلال الجلسة",
            style="Card.TLabelframe",
            padding=8,
        )
        history_box.pack(fill="both", expand=True, pady=(10, 0))

        columns = ("id", "name", "score", "indicators", "status")
        self.tree = ttk.Treeview(history_box, columns=columns, show="headings", height=5)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="الاسم")
        self.tree.heading("score", text="Risk Score")
        self.tree.heading("indicators", text="المؤشرات")
        self.tree.heading("status", text="الحالة")

        self.tree.column("id", width=60, anchor="center")
        self.tree.column("name", width=120)
        self.tree.column("score", width=95, anchor="center")
        self.tree.column("indicators", width=165)
        self.tree.column("status", width=250)

        self.tree.tag_configure("normal_row", foreground=self.COLOR_NORMAL)
        self.tree.tag_configure("moderate_row", foreground=self.COLOR_MODERATE)
        self.tree.tag_configure("high_row", foreground=self.COLOR_HIGH)

        scrollbar = ttk.Scrollbar(history_box, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_ranges_tab(self):
        range_card = ttk.Labelframe(
            self.tab_ranges,
            text="الحدود المرجعية المستخدمة في الكشف عن المؤشرات الصوتية",
            style="Card.TLabelframe",
            padding=12,
        )
        range_card.pack(fill="both", expand=True)

        range_cols = ("metric", "min_val", "max_val")
        range_tree = ttk.Treeview(range_card, columns=range_cols, show="headings", height=8)
        range_tree.heading("metric", text="المؤشر (Metric)")
        range_tree.heading("min_val", text="الحد الأدنى (Min)")
        range_tree.heading("max_val", text="الحد الأعلى (Max)")

        range_tree.column("metric", width=200)
        range_tree.column("min_val", width=160, anchor="center")
        range_tree.column("max_val", width=160, anchor="center")

        for metric, bounds in NORMAL_RANGES.items():
            min_v = bounds[0] if len(bounds) > 0 else "—"
            max_v = bounds[1] if len(bounds) > 1 else "—"
            range_tree.insert("", "end", values=(metric, min_v, max_v))

        range_tree.pack(fill="both", expand=True)

    def clear_inputs(self):
        defaults = {
            "patient_id": "",
            "patient_name": "",
            "jitter": "",
            "shimmer": "",
            "hnr": "",
            "speech_rate": "",
            "signal_std": "0.0",
            "age_factor": "1.0",
        }
        for key, val in defaults.items():
            self.inputs[key].delete(0, tk.END)
            self.inputs[key].insert(0, val)

    def run_analysis(self):
        patient_id = self.inputs["patient_id"].get().strip()
        patient_name = self.inputs["patient_name"].get().strip() or "Unknown"

        if not patient_id:
            messagebox.showwarning("تنبيه", "يرجى إدخال معرّف المريض (Patient ID).")
            return

        try:
            jitter = float(self.inputs["jitter"].get().strip())
            shimmer = float(self.inputs["shimmer"].get().strip())
            hnr = float(self.inputs["hnr"].get().strip())
            speech_rate = float(self.inputs["speech_rate"].get().strip())
            signal_std = float(self.inputs["signal_std"].get().strip() or "0.0")
            age_factor = float(self.inputs["age_factor"].get().strip() or "1.0")
        except ValueError:
            messagebox.showerror("خطأ في البيانات", "تأكدي أن جميع قيم المؤشرات أرقام صحيحة أو عشرية.")
            return

        try:
            engine = NeuroDiagnosticSystem(
                patient_id=patient_id,
                patient_name=patient_name,
                jitter=jitter,
                shimmer=shimmer,
                hnr=hnr,
                speech_rate=speech_rate,
                signal_std=signal_std,
            )
            result = engine.analyze(age_factor=age_factor)
        except Exception as exc:
            messagebox.showerror("خطأ في التحليل", str(exc))
            return

        indicators_list = sorted(result["indicators"]) if result["indicators"] else []
        indicators_str = ", ".join(indicators_list) if indicators_list else "None (Normal)"
        risk_score = result["risk_score"]
        status = result["status"]
        tone = self._status_color(status)

        self.lbl_status_badge.config(text=f"الحالة: {status}", fg=tone)
        self.lbl_risk_score.config(text=f"درجة الخطورة (Risk Score): {risk_score}", fg=tone)
        self.lbl_indicators.config(text=f"المؤشرات المكتشفة: {indicators_str}")

        summary_msg = (
            f"المريض: {patient_name} (ID: {patient_id})\n"
            f"Jitter={jitter} | Shimmer={shimmer} | HNR={hnr} | Rate={speech_rate}\n"
            f"Signal STD={signal_std} | Age Factor={age_factor}\n"
            f"Risk Score: {risk_score} -> {status}"
        )
        self.txt_summary.config(state="normal")
        self.txt_summary.delete("1.0", tk.END)
        self.txt_summary.insert(tk.END, summary_msg)
        self.txt_summary.config(state="disabled")

        lowered = status.lower()
        row_tag = "high_row" if "high" in lowered else ("moderate_row" if "moderate" in lowered else "normal_row")
        self.tree.insert("", 0, values=(patient_id, patient_name, risk_score, indicators_str, status), tags=(row_tag,))


def launch_gui():
    root = tk.Tk()
    VoiceNeuroApp(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()