import tkinter as tk
from tkinter import ttk
import cv2
from PIL import Image, ImageTk

from gesture_detector import HandGestureDetector


class HandGestureApp:
    """واجهة رسومية لعرض بث الكاميرا وتصنيف حركات اليد لحظياً."""

    def __init__(self, root):
        self.root = root
        self.root.title("نظام التعرف على حركات اليد باستخدام الكاميرا - مشروع رقم 36")
        self.root.geometry("920x620")
        self.root.configure(bg="#121826")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.detector = HandGestureDetector(camera_index=0)
        self.is_running = False
        self.photo = None

        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#1e293b", pady=12, padx=16)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="نظام التعرف على حركات اليد باستخدام الكاميرا (OpenCV + Tkinter + PIL)",
            font=("Segoe UI", 15, "bold"),
            bg="#1e293b",
            fg="#f8fafc",
        ).pack()

        tk.Label(
            header,
            text="يكتشف اليد ويحلل زوايا الأصابع لحظياً مع عرض عدد الأصابع المفتوحة",
            font=("Segoe UI", 10),
            bg="#1e293b",
            fg="#94a3b8",
        ).pack(pady=(3, 0))

        main_frame = tk.Frame(self.root, bg="#121826", padx=16, pady=14)
        main_frame.pack(fill=tk.BOTH, expand=True)

        video_card = tk.Frame(main_frame, bg="#1e293b", bd=1, relief=tk.SOLID, padx=10, pady=10)
        video_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))

        self.video_label = tk.Label(
            video_card,
            text="الكاميرا متوقفة حالياً\nاضغط على (تشغيل الكاميرا) للبدء",
            font=("Segoe UI", 13),
            bg="#0f172a",
            fg="#cbd5e1",
            width=64,
            height=24,
        )
        self.video_label.pack(fill=tk.BOTH, expand=True)

        side_panel = tk.Frame(main_frame, bg="#1e293b", width=270, padx=14, pady=14)
        side_panel.pack(side=tk.RIGHT, fill=tk.Y)
        side_panel.pack_propagate(False)

        tk.Label(
            side_panel,
            text="لوحة النتائج",
            font=("Segoe UI", 13, "bold"),
            bg="#1e293b",
            fg="#38bdf8",
        ).pack(anchor="e", pady=(0, 10))

        tk.Label(
            side_panel,
            text=":حالة الكشف",
            font=("Segoe UI", 10, "bold"),
            bg="#1e293b",
            fg="#94a3b8",
        ).pack(anchor="e")

        self.status_var = tk.StringVar(value="متوقف")
        tk.Label(
            side_panel,
            textvariable=self.status_var,
            font=("Segoe UI", 11, "bold"),
            bg="#0f172a",
            fg="#facc15",
            pady=6,
            padx=8,
        ).pack(fill=tk.X, pady=(4, 12))

        tk.Label(
            side_panel,
            text=":الحركة المكتشفة",
            font=("Segoe UI", 10, "bold"),
            bg="#1e293b",
            fg="#94a3b8",
        ).pack(anchor="e")

        self.gesture_var = tk.StringVar(value="—")
        tk.Label(
            side_panel,
            textvariable=self.gesture_var,
            font=("Segoe UI", 12, "bold"),
            bg="#0f172a",
            fg="#4ade80",
            pady=8,
            padx=8,
            wraplength=230,
            justify="right",
        ).pack(fill=tk.X, pady=(4, 12))

        tk.Label(
            side_panel,
            text=":عدد الأصابع المفتوحة",
            font=("Segoe UI", 10, "bold"),
            bg="#1e293b",
            fg="#94a3b8",
        ).pack(anchor="e")

        self.count_var = tk.StringVar(value="0")
        tk.Label(
            side_panel,
            textvariable=self.count_var,
            font=("Segoe UI", 18, "bold"),
            bg="#0f172a",
            fg="#f8fafc",
            pady=6,
        ).pack(fill=tk.X, pady=(4, 16))

        ttk.Separator(side_panel, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=(0, 14))

        self.start_btn = tk.Button(
            side_panel,
            text="▶ تشغيل الكاميرا",
            font=("Segoe UI", 11, "bold"),
            bg="#16a34a",
            fg="white",
            activebackground="#15803d",
            activeforeground="white",
            relief=tk.FLAT,
            pady=8,
            cursor="hand2",
            command=self.start_camera,
        )
        self.start_btn.pack(fill=tk.X, pady=(0, 8))

        self.stop_btn = tk.Button(
            side_panel,
            text="⏹ إيقاف الكاميرا",
            font=("Segoe UI", 11, "bold"),
            bg="#dc2626",
            fg="white",
            activebackground="#b91c1c",
            activeforeground="white",
            relief=tk.FLAT,
            pady=8,
            cursor="hand2",
            state=tk.DISABLED,
            command=self.stop_camera,
        )
        self.stop_btn.pack(fill=tk.X)

        tk.Label(
            side_panel,
            text="الحركات المدعومة:\n• قبضة مغلقة (0)\n• إشارة إصبع واحد (1)\n• إشارة إصبعين / سلام (2)\n• إشارة ثلاثة أصابع (3)\n• إشارة أربعة أصابع (4)\n• كف مفتوح (5)",
            font=("Segoe UI", 9),
            bg="#1e293b",
            fg="#cbd5e1",
            justify="right",
        ).pack(anchor="e", pady=(16, 0))

    def start_camera(self):
        if self.is_running:
            return

        if not self.detector.start_camera():
            self.status_var.set("تعذر فتح الكاميرا")
            self.gesture_var.set("تحقق من اتصال الكاميرا أو صلاحياتها")
            return

        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_var.set("الكاميرا تعمل")
        self._update_frame()

    def stop_camera(self):
        self.is_running = False
        self.detector.stop_camera()
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_var.set("متوقف")
        self.gesture_var.set("—")
        self.count_var.set("0")
        self.photo = None
        self.video_label.config(
            image="",
            text="الكاميرا متوقفة حالياً\nاضغط على (تشغيل الكاميرا) للبدء",
        )

    def _update_frame(self):
        if not self.is_running:
            return

        frame_bgr, gesture_label, finger_count, hand_detected = self.detector.process_frame()

        if frame_bgr is not None:
            display_w = max(self.video_label.winfo_width(), 480)
            display_h = max(self.video_label.winfo_height(), 360)
            resized = cv2.resize(frame_bgr, (display_w, display_h), interpolation=cv2.INTER_AREA)

            frame_rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            self.photo = ImageTk.PhotoImage(image=img)
            self.video_label.config(image=self.photo, text="")

            if hand_detected:
                self.status_var.set("تم رصد اليد")
                self.gesture_var.set(gesture_label)
                self.count_var.set(str(finger_count))
            else:
                self.status_var.set("بانتظار ظهور اليد")
                self.gesture_var.set(gesture_label)
                self.count_var.set("0")

        self.root.after(15, self._update_frame)

    def on_close(self):
        self.is_running = False
        self.detector.stop_camera()
        self.root.destroy()


if __name__ == "__main__":
    root_window = tk.Tk()
    app = HandGestureApp(root_window)
    root_window.mainloop()