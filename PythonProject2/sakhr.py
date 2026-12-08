
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from gtts import gTTS
import pygame
import os
import threading


pygame.mixer.init()


root = tk.Tk()
root.title("نظام تحويل النص إلى صوت")
root.geometry("750x600")
root.configure(bg="#172033")
root.resizable(False, False)


BG = "#172033"
CARD = "#243149"
ACCENT = "#3498db"
WHITE = "#ffffff"

title = tk.Label(
    root,
    text="🎙 نظام تحويل النص إلى صوت",
    font=("Arial", 23, "bold"),
    bg=BG,
    fg=WHITE
)
title.pack(pady=20)


frame = tk.Frame(root, bg=CARD, padx=15, pady=15)
frame.pack(padx=25, pady=10, fill="both")

tk.Label(
    frame,
    text="أدخل النص الذي تريد تحويله إلى صوت:",
    font=("Arial", 14, "bold"),
    bg=CARD,
    fg=WHITE
).pack(anchor="e", pady=10)

text_area = tk.Text(
    frame,
    height=10,
    font=("Arial", 14),
    wrap="word",
    bg="#ffffff",
    fg="#222222"
)
text_area.pack(fill="both", pady=10)

# اختيار اللغة
tk.Label(
    frame,
    text="اختر لغة الصوت:",
    font=("Arial", 12),
    bg=CARD,
    fg=WHITE
).pack(anchor="e", pady=5)

language = ttk.Combobox(
    frame,
    values=["العربية", "الإنجليزية", "الفرنسية"],
    state="readonly",
    font=("Arial", 12),
    justify="center"
)
language.current(0)
language.pack(fill="x", pady=5)

languages = {
    "العربية": "ar",
    "الإنجليزية": "en",
    "الفرنسية": "fr"
}

# حالة البرنامج
status = tk.Label(
    root,
    text="جاهز لتحويل النص",
    font=("Arial", 11),
    bg=BG,
    fg="#2ecc71"
)
status.pack(pady=10)

audio_file = "output.mp3"


def convert_text():
    global audio_file

    text = text_area.get("1.0", "end-1c").strip()

    if not text:
        messagebox.showwarning("تنبيه", "يرجى إدخال النص أولاً")
        return

    lang = languages[language.get()]

    try:
        status.config(text="جاري تحويل النص...", fg="#f1c40f")

        tts = gTTS(text=text, lang=lang)
        tts.save(audio_file)

        status.config(
            text="تم تحويل النص بنجاح!",
            fg="#2ecc71"
        )

        messagebox.showinfo(
            "نجاح",
            "تم إنشاء الملف الصوتي بنجاح"
        )

    except Exception as e:
        status.config(text="حدث خطأ أثناء التحويل", fg="red")
        messagebox.showerror("خطأ", str(e))


# تشغيل الصوت
def play_audio():
    if not os.path.exists(audio_file):
        messagebox.showwarning("تنبيه", "قم بتحويل النص أولاً")
        return

    try:
        pygame.mixer.music.load(audio_file)
        pygame.mixer.music.play()
        status.config(text="جاري تشغيل الصوت...", fg="#2ecc71")
    except Exception as e:
        messagebox.showerror("خطأ", str(e))



def stop_audio():
    pygame.mixer.music.stop()
    status.config(text="تم إيقاف الصوت", fg="#e67e22")


def save_audio():
    if not os.path.exists(audio_file):
        messagebox.showwarning("تنبيه", "قم بتحويل النص أولاً")
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".mp3",
        filetypes=[("MP3 Audio", "*.mp3")],
        title="حفظ الملف الصوتي"
    )

    if path:
        import shutil
        shutil.copy(audio_file, path)
        messagebox.showinfo("نجاح", "تم حفظ الملف بنجاح")


# إطار الأزرار
buttons = tk.Frame(root, bg=BG)
buttons.pack(pady=15)

def make_button(parent, text, command, color):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=("Arial", 12, "bold"),
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        relief="flat",
        padx=15,
        pady=12,
        cursor="hand2"
    )

make_button(
    buttons, "🔊 تحويل النص",
    convert_text, "#2980b9"
).grid(row=0, column=0, padx=5)

make_button(
    buttons, "▶ تشغيل الصوت",
    play_audio, "#27ae60"
).grid(row=0, column=1, padx=5)

make_button(
    buttons, "⏹ إيقاف",
    stop_audio, "#c0392b"
).grid(row=0, column=2, padx=5)

make_button(
    buttons, "💾 حفظ الصوت",
    save_audio, "#8e44ad"
).grid(row=0, column=3, padx=5)

# تشغيل البرنامج
root.mainloop()


