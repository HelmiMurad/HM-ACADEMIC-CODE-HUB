import tkinter as tk
from tkinter import messagebox
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score

# -----------------------------
# Train the KNN model
# -----------------------------
digits = load_digits()
X_train, X_test, y_train, y_test = train_test_split(
    digits.data, digits.target, test_size=0.20, random_state=42, stratify=digits.target
)

model = KNeighborsClassifier(n_neighbors=3, weights="distance")
model.fit(X_train, y_train)
accuracy = accuracy_score(y_test, model.predict(X_test))

# -----------------------------
# Main window
# -----------------------------
root = tk.Tk()
root.title("Handwritten Digit Recognition | KNN")
root.geometry("680x760")
root.minsize(620, 700)
root.configure(bg="#101827")

title = tk.Label(
    root, text="Handwritten Digit Recognition",
    font=("Arial", 22, "bold"), bg="#101827", fg="#f8fafc"
)
title.pack(pady=(22, 5))

subtitle = tk.Label(
    root, text="نظام التعرف على الأرقام المكتوبة يدوياً باستخدام KNN",
    font=("Arial", 13), bg="#101827", fg="#cbd5e1"
)
subtitle.pack(pady=(0, 18))

instructions = tk.Label(
    root, text="ارسم رقماً واحداً من 0 إلى 9 داخل المربع الأبيض",
    font=("Arial", 12), bg="#101827", fg="#93c5fd"
)
instructions.pack(pady=(0, 10))

# Drawing canvas and backing image
CANVAS_SIZE = 320
canvas = tk.Canvas(
    root, width=CANVAS_SIZE, height=CANVAS_SIZE,
    bg="white", highlightthickness=4, highlightbackground="#3b82f6",
    cursor="pencil"
)
canvas.pack(pady=8)

image = Image.new("L", (CANVAS_SIZE, CANVAS_SIZE), 255)
draw = ImageDraw.Draw(image)
last_x = last_y = None

def start_draw(event):
    global last_x, last_y
    last_x, last_y = event.x, event.y
    # Draw a dot if the user taps without moving
    r = 10
    canvas.create_oval(event.x-r, event.y-r, event.x+r, event.y+r,
                       fill="#111111", outline="#111111")
    draw.ellipse((event.x-r, event.y-r, event.x+r, event.y+r), fill=0)

def draw_digit(event):
    global last_x, last_y
    if last_x is not None:
        canvas.create_line(
            last_x, last_y, event.x, event.y,
            fill="#111111", width=20, capstyle=tk.ROUND, joinstyle=tk.ROUND,
            smooth=True, splinesteps=36
        )
        draw.line((last_x, last_y, event.x, event.y), fill=0, width=20)
        r = 10
        draw.ellipse((event.x-r, event.y-r, event.x+r, event.y+r), fill=0)
    last_x, last_y = event.x, event.y

def stop_draw(_event):
    global last_x, last_y
    last_x = last_y = None

canvas.bind("<Button-1>", start_draw)
canvas.bind("<B1-Motion>", draw_digit)
canvas.bind("<ButtonRelease-1>", stop_draw)

def prepare_input(pil_image):
    """Crop the ink, preserve aspect ratio, center it in an 8x8 image."""
    gray = ImageOps.grayscale(pil_image)
    # Ink is dark; create a bounding box around it.
    mask = gray.point(lambda p: 255 if p < 220 else 0)
    bbox = mask.getbbox()
    if bbox is None:
        return None

    cropped = gray.crop(bbox)
    # Convert dark ink to white foreground on black background.
    cropped = ImageOps.invert(cropped)

    # Fit into a 6x6 area, then center in an 8x8 image.
    cropped.thumbnail((6, 6), Image.Resampling.LANCZOS)
    small = Image.new("L", (8, 8), 0)
    x = (8 - cropped.width) // 2
    y = (8 - cropped.height) // 2
    small.paste(cropped, (x, y))

    # The sklearn digits dataset uses values from 0 to 16.
    arr = np.asarray(small, dtype=np.float32)
    arr = (arr / 255.0) * 16.0
    return arr.reshape(1, 64)

def recognize():
    sample = prepare_input(image)
    if sample is None:
        messagebox.showwarning("تنبيه", "ارسم رقماً أولاً ثم اضغط على زر التعرف.")
        return

    prediction = int(model.predict(sample)[0])
    probabilities = model.predict_proba(sample)[0]
    confidence = float(probabilities[prediction] * 100)

    result_label.config(text=f"الرقم المتوقع: {prediction}", fg="#4ade80")
    confidence_label.config(text=f"درجة ترجيح النموذج: {confidence:.1f}%")

def clear_canvas():
    global image, draw
    canvas.delete("all")
    image = Image.new("L", (CANVAS_SIZE, CANVAS_SIZE), 255)
    draw = ImageDraw.Draw(image)
    result_label.config(text="الرقم المتوقع: —", fg="#f8fafc")
    confidence_label.config(text="درجة الترجيح: —")

# Buttons
button_frame = tk.Frame(root, bg="#101827")
button_frame.pack(pady=18)

recognize_button = tk.Button(
    button_frame, text="التعرف على الرقم", command=recognize,
    font=("Arial", 13, "bold"), bg="#2563eb", fg="white",
    activebackground="#1d4ed8", activeforeground="white",
    relief="flat", padx=20, pady=11, cursor="hand2"
)
recognize_button.grid(row=0, column=0, padx=9)

clear_button = tk.Button(
    button_frame, text="مسح", command=clear_canvas,
    font=("Arial", 13, "bold"), bg="#dc2626", fg="white",
    activebackground="#b91c1c", activeforeground="white",
    relief="flat", padx=28, pady=11, cursor="hand2"
)
clear_button.grid(row=0, column=1, padx=9)

result_label = tk.Label(
    root, text="الرقم المتوقع: —", font=("Arial", 21, "bold"),
    bg="#101827", fg="#f8fafc"
)
result_label.pack(pady=(8, 4))

confidence_label = tk.Label(
    root, text="درجة الترجيح: —", font=("Arial", 12),
    bg="#101827", fg="#cbd5e1"
)
confidence_label.pack(pady=4)

accuracy_label = tk.Label(
    root,
    text=f"دقة النموذج على بيانات الاختبار: {accuracy * 100:.2f}%",
    font=("Arial", 11, "bold"), bg="#101827", fg="#fbbf24"
)
accuracy_label.pack(pady=(14, 4))

note = tk.Label(
    root,
    text="ملاحظة: هذا نموذج تعليمي أولي يعتمد على مجموعة بيانات Scikit-learn.",
    font=("Arial", 9), bg="#101827", fg="#94a3b8"
)
note.pack(pady=(2, 15))

root.mainloop()
