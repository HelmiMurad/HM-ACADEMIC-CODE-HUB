import gradio as gr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import tempfile
import os
import zipfile

SUBJECTS = [
    "Python",
    "Artificial_Intelligence",
    "Database",
    "Data_Structures",
    "Computer_Skills",
]

COLUMNS = ["Student_ID", "Name", "Gender", "Age", "Department"] + SUBJECTS


def prepare_data(file):
    if file is None:
        return None, "ارفع ملف CSV أولاً."
    try:
        df = pd.read_csv(file.name)
        missing = [col for col in COLUMNS if col not in df.columns]
        if missing:
            return None, "الأعمدة الناقصة: " + ", ".join(missing)
        for subject in SUBJECTS:
            df[subject] = pd.to_numeric(df[subject], errors="coerce").fillna(0)
        df["Total"] = df[SUBJECTS].sum(axis=1)
        df["Average"] = df[SUBJECTS].mean(axis=1).round(2)
        return df, f"تم تحميل {len(df)} طالباً بنجاح."
    except Exception as exc:
        return None, f"تعذر قراءة الملف: {exc}"


def analyze(file):
    df, message = prepare_data(file)
    if df is None:
        return message, None, None, None
    summary = (
        f"عدد الطلاب: {len(df)}\n"
        f"المتوسط العام: {df['Average'].mean():.2f}\n"
        f"أعلى متوسط: {df['Average'].max():.2f}\n"
        f"أقل متوسط: {df['Average'].min():.2f}\n"
        f"عدد المتفوقين (80 فأعلى): {(df['Average'] >= 80).sum()}"
    )
    ranking = df.sort_values("Average", ascending=False)
    subject_means = df[SUBJECTS].mean().round(2)
    fig, ax = plt.subplots(figsize=(9, 4))
    subject_means.plot(kind="bar", ax=ax)
    ax.set_title("Average Grade by Subject")
    ax.set_ylabel("Average")
    ax.set_ylim(0, 100)
    ax.tick_params(axis="x", rotation=25)
    fig.tight_layout()
    return message + "\n\n" + summary, ranking, subject_means.rename("Average").reset_index(names="Subject"), fig


def search_student(file, student_id):
    df, message = prepare_data(file)
    if df is None:
        return message, None
    found = df[df["Student_ID"].astype(str) == str(student_id).strip()]
    if found.empty:
        return "لم يتم العثور على طالب بهذا الرقم.", None
    return "تم العثور على الطالب.", found


def export_reports(file):
    df, message = prepare_data(file)
    if df is None:
        return None, message
    ranking = df.sort_values("Average", ascending=False)
    subject_stats = pd.DataFrame({
        "Subject": SUBJECTS,
        "Mean": [df[s].mean() for s in SUBJECTS],
        "Maximum": [df[s].max() for s in SUBJECTS],
        "Minimum": [df[s].min() for s in SUBJECTS],
    })
    temp_dir = tempfile.mkdtemp()
    students_path = os.path.join(temp_dir, "students_analysis.csv")
    ranking_path = os.path.join(temp_dir, "student_ranking.csv")
    subjects_path = os.path.join(temp_dir, "subject_statistics.csv")
    zip_path = os.path.join(temp_dir, "AFAQ_Reports.zip")
    df.to_csv(students_path, index=False)
    ranking.to_csv(ranking_path, index=False)
    subject_stats.to_csv(subjects_path, index=False)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(students_path, "students_analysis.csv")
        archive.write(ranking_path, "student_ranking.csv")
        archive.write(subjects_path, "subject_statistics.csv")
    return zip_path, "تم تجهيز التقارير."


with gr.Blocks(title="AFAQ | Student Academic Analysis", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        "# AFAQ | نظام تحليل الأداء الأكاديمي\n"
        "### لوحة ويب لتحليل بيانات الطلاب باستخدام Python وNumPy وPandas\n"
        "ارفع ملف CSV يحتوي على بيانات الطلاب والمواد الخمس المطلوبة."
    )
    with gr.Row():
        file_input = gr.File(label="ملف بيانات الطلاب CSV", file_types=[".csv"])
    status = gr.Textbox(label="حالة الملف", interactive=False)
    with gr.Tab("لوحة التحليل"):
        analyze_btn = gr.Button("تحليل البيانات", variant="primary")
        summary = gr.Textbox(label="ملخص المؤشرات", lines=7, interactive=False)
        ranking_table = gr.Dataframe(label="ترتيب الطلاب حسب المتوسط", interactive=False)
        subject_table = gr.Dataframe(label="متوسط كل مادة", interactive=False)
        chart = gr.Plot(label="مقارنة متوسطات المواد")
        analyze_btn.click(analyze, inputs=file_input, outputs=[status, ranking_table, subject_table, chart])
        analyze_btn.click(analyze, inputs=file_input, outputs=[summary, ranking_table, subject_table, chart], show_progress="hidden")
    with gr.Tab("البحث عن طالب"):
        student_id = gr.Textbox(label="الرقم الجامعي")
        search_btn = gr.Button("بحث")
        search_status = gr.Textbox(label="النتيجة", interactive=False)
        student_result = gr.Dataframe(label="بيانات الطالب", interactive=False)
        search_btn.click(search_student, inputs=[file_input, student_id], outputs=[search_status, student_result])
    with gr.Tab("تصدير التقارير"):
        export_btn = gr.Button("إنشاء التقارير وتنزيلها", variant="primary")
        export_status = gr.Textbox(label="الحالة", interactive=False)
        report_file = gr.File(label="ملف التقارير ZIP")
        export_btn.click(export_reports, inputs=file_input, outputs=[report_file, export_status])

    gr.Markdown(
        "---\n"
        "**ملاحظة:** يجب أن يحتوي ملف CSV على الأعمدة: "
        "`Student_ID, Name, Gender, Age, Department` ثم أسماء المواد الخمسة كما هي موضحة في الكود."
    )

if __name__ == "__main__":
    demo.launch()
