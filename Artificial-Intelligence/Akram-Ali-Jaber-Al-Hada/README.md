# Handwritten Digit Recognition Using KNN

**Student Name:** Akram Ali Jaber Al-Hada  
**Course:** Artificial Intelligence  
**Project Title:** نظام التعرف على الأرقام المكتوبة يدوياً باستخدام خوارزمية KNN

## Project Description
A beginner-friendly Python desktop application that lets the user draw a handwritten digit (0–9) with the mouse and predicts the digit using the K-Nearest Neighbors (KNN) algorithm.

## Technologies
- Python
- Tkinter for the graphical user interface
- NumPy for numerical arrays
- Pillow for image processing
- Scikit-learn for the dataset, KNN model, and evaluation

## Installation
Run this command in the `Source-Code` directory:

```bash
python -m pip install -r requirements.txt
```

## Run
```bash
python main.py
```

Draw one digit in the white canvas, then select **التعرف على الرقم**. Use **مسح** to clear the canvas.

## Dataset and Evaluation
This educational version uses Scikit-learn's built-in `load_digits` dataset (8×8 grayscale digit images). The displayed test accuracy is measured on a held-out test split. The displayed prediction score is the model's estimated class probability and is not a guarantee of correctness.

## Project Structure
```text
Akram-Ali-Jaber-Al-Hada/
├── README.md
├── Source-Code/
│   ├── main.py
│   └── requirements.txt
└── Project-Files/
```
