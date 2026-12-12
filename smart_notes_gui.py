import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4
import tkinter as tk
from tkinter import messagebox

NOTES_FILE = Path(__file__).with_name("notes.json")

# ألوان الواجهة
BACKGROUND = "#F3F4F6"
PANEL = "#FFFFFF"
PRIMARY = "#5B5FEF"
PRIMARY_DARK = "#484BC7"
TEXT_COLOR = "#20233A"
MUTED = "#73778C"
BORDER = "#E1E3EB"
DANGER = "#E65363"


class SmartNotesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("المفكرة الإلكترونية | Smart Notes")
        self.root.geometry("950x620")
        self.root.minsize(720, 500)
        self.root.configure(bg=BACKGROUND)

        self.notes = self.load_notes()
        self.visible_notes = []
        self.current_id = None

        self.build_interface()
        self.refresh_list()

    def load_notes(self):
        if not NOTES_FILE.exists():
            return []

        try:
            with NOTES_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            messagebox.showwarning(
                "تنبيه",
                "تعذرت قراءة ملف الملاحظات. ستبدأ المفكرة بقائمة فارغة."
            )
            return []

    def save_to_file(self):
        try:
            with NOTES_FILE.open("w", encoding="utf-8") as file:
                json.dump(self.notes, file, ensure_ascii=False, indent=2)
        except OSError as error:
            messagebox.showerror("خطأ", f"تعذر حفظ الملاحظات:\n{error}")

    def build_interface(self):
        # شريط العنوان
        header = tk.Frame(self.root, bg=PRIMARY, height=90)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="المفكرة الإلكترونية",
            font=("Tahoma", 22, "bold"),
            bg=PRIMARY,
            fg="white",
            anchor="e"
        ).pack(side="right", padx=25, pady=(14, 0))

        tk.Label(
            header,
            text="اكتب ملاحظاتك اليومية واحفظها للرجوع إليها في أي وقت",
            font=("Tahoma", 10),
            bg=PRIMARY,
            fg="#E9E9FF",
            anchor="e"
        ).pack(side="right", padx=25)

        # المحتوى الرئيسي
        body = tk.Frame(self.root, bg=BACKGROUND)
        body.pack(fill="both", expand=True, padx=18, pady=18)

        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        # لوحة كتابة الملاحظة
        editor = tk.Frame(body, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        editor.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        editor.grid_columnconfigure(0, weight=1)
        editor.grid_rowconfigure(3, weight=1)

        tk.Label(
            editor,
            text="عنوان الملاحظة",
            font=("Tahoma", 10, "bold"),
            bg=PANEL,
            fg=TEXT_COLOR,
            anchor="e"
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 6))

        self.title_entry = tk.Entry(
            editor,
            font=("Tahoma", 12),
            justify="right",
            relief="flat",
            bg="#F7F7FB",
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR
        )
        self.title_entry.grid(row=1, column=0, sticky="ew", padx=18, ipady=10)

        tk.Label(
            editor,
            text="نص الملاحظة",
            font=("Tahoma", 10, "bold"),
            bg=PANEL,
            fg=TEXT_COLOR,
            anchor="e"
        ).grid(row=2, column=0, sticky="ew", padx=18, pady=(16, 6))

        text_frame = tk.Frame(editor, bg="#F7F7FB")
        text_frame.grid(row=3, column=0, sticky="nsew", padx=18, pady=(0, 15))
        text_frame.grid_columnconfigure(0, weight=1)
        text_frame.grid_rowconfigure(0, weight=1)

        self.content_text = tk.Text(
            text_frame,
            font=("Tahoma", 11),
            wrap="word",
            undo=True,
            relief="flat",
            bg="#F7F7FB",
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            padx=10,
            pady=10
        )
        self.content_text.grid(row=0, column=0, sticky="nsew")

        scrollbar = tk.Scrollbar(text_frame, command=self.content_text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.content_text.configure(yscrollcommand=scrollbar.set)

        buttons = tk.Frame(editor, bg=PANEL)
        buttons.grid(row=4, column=0, sticky="ew", padx=18, pady=(0, 18))

        self.make_button(buttons, "ملاحظة جديدة", self.new_note, "#E9EAFE", PRIMARY).pack(
            side="right", padx=(8, 0)
        )
        self.make_button(buttons, "حفظ الملاحظة", self.save_note, PRIMARY, "white").pack(
            side="right"
        )

        # لوحة قائمة الملاحظات والبحث
        sidebar = tk.Frame(body, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        sidebar.grid(row=0, column=1, sticky="nsew")
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(3, weight=1)

        tk.Label(
            sidebar,
            text="ملاحظاتي",
            font=("Tahoma", 14, "bold"),
            bg=PANEL,
            fg=TEXT_COLOR,
            anchor="e"
        ).grid(row=0, column=0, sticky="ew", padx=16, pady=(18, 10))

        self.search_entry = tk.Entry(
            sidebar,
            font=("Tahoma", 10),
            justify="right",
            relief="flat",
            bg="#F7F7FB",
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR
        )
        self.search_entry.grid(row=1, column=0, sticky="ew", padx=16, ipady=9)
        self.search_entry.insert(0, "ابحث في الملاحظات...")
        self.search_entry.bind("<FocusIn>", self.clear_search_placeholder)
        self.search_entry.bind("<KeyRelease>", lambda event: self.refresh_list())

        tk.Label(
            sidebar,
            text="اختر ملاحظة لعرضها أو تعديلها",
            font=("Tahoma", 9),
            bg=PANEL,
            fg=MUTED,
            anchor="e"
        ).grid(row=2, column=0, sticky="ew", padx=16, pady=(10, 5))

        list_frame = tk.Frame(sidebar, bg=PANEL)
        list_frame.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 12))
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(0, weight=1)

        self.notes_list = tk.Listbox(
            list_frame,
            font=("Tahoma", 10),
            justify="right",
            activestyle="none",
            selectbackground=PRIMARY,
            selectforeground="white",
            bg="#FAFAFC",
            fg=TEXT_COLOR,
            relief="flat",
            highlightthickness=0
        )
        self.notes_list.grid(row=0, column=0, sticky="nsew")
        self.notes_list.bind("<<ListboxSelect>>", self.select_note)

        list_scrollbar = tk.Scrollbar(list_frame, command=self.notes_list.yview)
        list_scrollbar.grid(row=0, column=1, sticky="ns")
        self.notes_list.configure(yscrollcommand=list_scrollbar.set)

        self.make_button(sidebar, "حذف الملاحظة المحددة", self.delete_note, "#FDEBED", DANGER).grid(
            row=4, column=0, sticky="ew", padx=16, pady=(0, 16), ipady=7
        )

        self.status_label = tk.Label(
            self.root,
            text="",
            font=("Tahoma", 9),
            bg=BACKGROUND,
            fg=MUTED,
            anchor="e"
        )
        self.status_label.pack(fill="x", padx=22, pady=(0, 8))

    @staticmethod
    def make_button(parent, text, command, background, foreground):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Tahoma", 10, "bold"),
            bg=background,
            fg=foreground,
            activebackground=PRIMARY_DARK if background == PRIMARY else background,
            activeforeground="white" if background == PRIMARY else foreground,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=8
        )

    def clear_search_placeholder(self, _event):
        if self.search_entry.get() == "ابحث في الملاحظات...":
            self.search_entry.delete(0, tk.END)

    def refresh_list(self):
        query = self.search_entry.get().strip().casefold()
        if query == "ابحث في الملاحظات...":
            query = ""

        self.visible_notes = [
            note for note in self.notes
            if query in note.get("title", "").casefold()
            or query in note.get("content", "").casefold()
        ]

        self.notes_list.delete(0, tk.END)
        for note in self.visible_notes:
            title = note.get("title", "بدون عنوان")
            date = note.get("updated_at", note.get("created_at", ""))
            self.notes_list.insert(tk.END, f"{title}   •   {date}")

        self.status_label.config(text=f"عدد الملاحظات: {len(self.notes)}")

    def select_note(self, _event=None):
        selection = self.notes_list.curselection()
        if not selection:
            return

        note = self.visible_notes[selection[0]]
        self.current_id = note["id"]

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, note.get("title", ""))

        self.content_text.delete("1.0", tk.END)
        self.content_text.insert("1.0", note.get("content", ""))

    def new_note(self):
        self.current_id = None
        self.notes_list.selection_clear(0, tk.END)
        self.title_entry.delete(0, tk.END)
        self.content_text.delete("1.0", tk.END)
        self.title_entry.focus_set()

    def save_note(self):
        title = self.title_entry.get().strip()
        content = self.content_text.get("1.0", "end-1c").strip()

        if not title:
            messagebox.showwarning("تنبيه", "يرجى كتابة عنوان للملاحظة.")
            self.title_entry.focus_set()
            return

        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        if self.current_id is None:
            note = {
                "id": str(uuid4()),
                "title": title,
                "content": content,
                "created_at": now,
                "updated_at": now
            }
            self.notes.append(note)
            self.current_id = note["id"]
        else:
            for note in self.notes:
                if note["id"] == self.current_id:
                    note["title"] = title
                    note["content"] = content
                    note["updated_at"] = now
                    break

        self.save_to_file()
        self.refresh_list()
        messagebox.showinfo("تم الحفظ", "تم حفظ الملاحظة بنجاح.")

    def delete_note(self):
        if self.current_id is None:
            messagebox.showwarning("تنبيه", "اختر ملاحظة من القائمة أولًا.")
            return

        if not messagebox.askyesno("تأكيد الحذف", "هل تريد حذف هذه الملاحظة؟"):
            return

        self.notes = [note for note in self.notes if note["id"] != self.current_id]
        self.save_to_file()
        self.new_note()
        self.refresh_list()


if __name__ == "__main__":
    root = tk.Tk()
    app = SmartNotesApp(root)
    root.mainloop()