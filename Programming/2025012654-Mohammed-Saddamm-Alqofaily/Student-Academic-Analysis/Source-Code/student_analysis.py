import numpy as np
import pandas as pd


SUBJECTS = {
    "Python": "Python",
    "Artificial Intelligence": "Artificial_Intelligence",
    "Database": "Database",
    "Data Structures": "Data_Structures",
    "Computer Skills": "Computer_Skills",
}

SUBJECT_COLUMNS = list(SUBJECTS.values())
BASE_COLUMNS = [
    "Student_ID",
    "Student_Name",
    "Gender",
    "Age",
    "Department",
]
ALL_COLUMNS = BASE_COLUMNS + SUBJECT_COLUMNS


def read_non_empty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


def read_integer(prompt, minimum=None, maximum=None):
    while True:
        try:
            value = int(input(prompt))
            if minimum is not None and value < minimum:
                print(f"Enter a number greater than or equal to {minimum}.")
                continue
            if maximum is not None and value > maximum:
                print(f"Enter a number less than or equal to {maximum}.")
                continue
            return value
        except ValueError:
            print("Invalid input. Enter an integer.")


def read_grade(prompt):
    while True:
        try:
            value = float(input(prompt))
            if 0 <= value <= 100:
                return value
            print("The grade must be between 0 and 100.")
        except ValueError:
            print("Invalid input. Enter a numeric grade.")


def enter_students(number=20):
    students = []
    used_ids = set()

    print("\n========== Student Data Entry ==========")
    print(f"You will enter data for {number} students.\n")

    for index in range(number):
        print(f"\n--- Student {index + 1} ---")

        while True:
            student_id = read_non_empty("Student ID: ")
            if student_id not in used_ids:
                used_ids.add(student_id)
                break
            print("This student ID is already in use. Enter another ID.")

        name = read_non_empty("Student name: ")
        gender = read_non_empty("Gender: ")
        age = read_integer("Age: ", minimum=1, maximum=100)
        department = read_non_empty("Department: ")

        record = {
            "Student_ID": student_id,
            "Student_Name": name,
            "Gender": gender,
            "Age": age,
            "Department": department,
        }

        print("Enter student grades (0 to 100):")
        for display_name, column_name in SUBJECTS.items():
            record[column_name] = read_grade(f"Grade {display_name}: ")

        students.append(record)

    return pd.DataFrame(students, columns=ALL_COLUMNS)


def analyze_with_numpy(df):
    print("\n========== NumPy Data Processing ==========")

    grades = df[SUBJECT_COLUMNS].to_numpy(dtype=float)

    totals = np.sum(grades, axis=1)
    averages = np.mean(grades, axis=1)

    highest = np.max(grades, axis=0)
    lowest = np.min(grades, axis=0)
    subject_means = np.mean(grades, axis=0)
    subject_std = np.std(grades, axis=0)

    result = df.copy()
    result["Total"] = totals
    result["Average"] = averages

    print("\nTotal and average grades for each student:")
    print(result[["Student_ID", "Student_Name", "Total", "Average"]].to_string(index=False))

    print("\nSubject statistics:")
    for i, column in enumerate(SUBJECT_COLUMNS):
        print(
            f"{column}: Highest={highest[i]:.2f}, "
            f"Lowest={lowest[i]:.2f}, "
            f"Mean={subject_means[i]:.2f}, "
            f"Standard deviation={subject_std[i]:.2f}"
        )

    above_90_mask = np.any(grades > 90, axis=1)
    below_50_mask = np.any(grades < 50, axis=1)

    print("\nStudents with at least one subject grade above 90:")
    print(result.loc[above_90_mask, ["Student_ID", "Student_Name"]].to_string(index=False))

    print("\nStudents with at least one subject grade below 50:")
    print(result.loc[below_50_mask, ["Student_ID", "Student_Name"]].to_string(index=False))

    print("\nSubject grades sorted in ascending and descending order:")
    for column in SUBJECT_COLUMNS:
        ascending = np.sort(grades[:, SUBJECT_COLUMNS.index(column)])
        descending = np.sort(grades[:, SUBJECT_COLUMNS.index(column)])[::-1]
        print(f"\n{column}")
        print("Ascending:", ascending)
        print("Descending:", descending)

    example_reshaped = grades[:, 0].reshape(-1, 1)
    print("\nReshape example: Python grades as a column array:")
    print(example_reshaped)

    return result


def analyze_with_pandas(df):
    print("\n========== Pandas Data Analysis ==========")

    result = df.copy()
    result["Total"] = result[SUBJECT_COLUMNS].sum(axis=1)
    result["Average"] = result[SUBJECT_COLUMNS].mean(axis=1)

    print("\n1) All student data:")
    print(result.to_string(index=False))

    print("\n2) First five students - head():")
    print(result.head().to_string(index=False))

    print("\n3) Last five students - tail():")
    print(result.tail().to_string(index=False))

    print("\n4) Student names only:")
    print(result["Student_Name"].to_string(index=False))

    search_id = input("\nEnter a student ID to search (or press Enter to skip): ").strip()
    if search_id:
        found = result.loc[result["Student_ID"] == search_id]
        if found.empty:
            print("No student was found with this ID.")
        else:
            print(found.to_string(index=False))

    print("\n5) Students with an average above 85:")
    print(result.loc[result["Average"] > 85].to_string(index=False))

    print("\n6) Failed students (average below 50):")
    print(result.loc[result["Average"] < 50].to_string(index=False))

    print("\n7) Students ranked by average, descending:")
    ranking = result.sort_values("Average", ascending=False)
    print(ranking.to_string(index=False))

    print("\n8) Number of students in each department:")
    print(result.groupby("Department")["Student_ID"].count())

    print("\n9) Average grade for each subject:")
    print(result[SUBJECT_COLUMNS].mean())

    print("\n10) Student with the highest average:")
    print(result.loc[[result["Average"].idxmax()]].to_string(index=False))

    print("\n11) Student with the lowest average:")
    print(result.loc[[result["Average"].idxmin()]].to_string(index=False))

    print("\n12) Descriptive statistics - describe():")
    print(result[SUBJECT_COLUMNS + ["Total", "Average"]].describe())

    return result, ranking


def create_reports(result, ranking):
    print("\n========== Creating and Saving Reports ==========")

    result.to_csv("students_report.csv", index=False, encoding="utf-8-sig")

    result.loc[result["Average"] >= 90].to_csv(
        "top_students.csv", index=False, encoding="utf-8-sig"
    )

    result.loc[result["Average"] >= 50].to_csv(
        "successful_students.csv", index=False, encoding="utf-8-sig"
    )
    result.loc[result["Average"] < 50].to_csv(
        "failed_students.csv", index=False, encoding="utf-8-sig"
    )

    ranking.to_csv("students_ranking.csv", index=False, encoding="utf-8-sig")

    subject_report = pd.DataFrame({
        "Subject": SUBJECT_COLUMNS,
        "Highest": result[SUBJECT_COLUMNS].max().values,
        "Lowest": result[SUBJECT_COLUMNS].min().values,
        "Average": result[SUBJECT_COLUMNS].mean().values,
        "Standard_Deviation": result[SUBJECT_COLUMNS].std(ddof=0).values,
    })
    subject_report.to_csv("subjects_report.csv", index=False, encoding="utf-8-sig")

    department_report = (
        result.groupby("Department")
        .size()
        .reset_index(name="Student_Count")
    )
    department_report.to_csv(
        "departments_report.csv", index=False, encoding="utf-8-sig"
    )

    print("The following report files were created:")
    for filename in [
        "students_report.csv",
        "top_students.csv",
        "successful_students.csv",
        "failed_students.csv",
        "students_ranking.csv",
        "subjects_report.csv",
        "departments_report.csv",
    ]:
        print("-", filename)


def csv_operations():
    print("\n========== CSV File Operations ==========")

    loaded_df = pd.read_csv("students.csv", dtype={"Student_ID": str})
    print("\nRead students.csv. Data:")
    print(loaded_df.to_string(index=False))

    answer = input(
        "\nDo you want to update a student grade? Enter yes to update or press Enter to skip: "
    ).strip().lower()

    if answer in ["yes", "y", "yes", "y"]:
        student_id = read_non_empty("Enter the student ID: ")

        print("Available subjects:")
        for number, column in enumerate(SUBJECT_COLUMNS, start=1):
            print(f"{number}. {column}")

        subject_number = read_integer(
            "Select a subject number: ", minimum=1, maximum=len(SUBJECT_COLUMNS)
        )
        selected_column = SUBJECT_COLUMNS[subject_number - 1]
        new_grade = read_grade("Enter the new grade: ")

        student_mask = loaded_df["Student_ID"] == student_id
        if not student_mask.any():
            print("Student not found. No changes were made.")
        else:
            loaded_df.loc[student_mask, selected_column] = new_grade
            loaded_df.to_csv("students.csv", index=False, encoding="utf-8-sig")
            print("The grade was updated and saved to students.csv.")

    loaded_df["Total"] = loaded_df[SUBJECT_COLUMNS].sum(axis=1)
    loaded_df["Average"] = loaded_df[SUBJECT_COLUMNS].mean(axis=1)
    loaded_df.to_csv("students_report.csv", index=False, encoding="utf-8-sig")

    print("\nFinal results after reading the file and any updates:")
    print(loaded_df.to_string(index=False))
    print("\nUpdated students_report.csv.")


def main():
    print("=" * 60)
    print("Student Data Management and Academic Performance Analysis System")
    print("Python + NumPy + Pandas")
    print("Prepared by: Enter your name here")
    print("=" * 60)

    number = read_integer(
        "\nHow many students do you want to enter? (Minimum 20): ", minimum=20
    )

    students_df = enter_students(number)

    students_df.to_csv("students.csv", index=False, encoding="utf-8-sig")
    print("\nStudent data saved to students.csv.")

    numpy_result = analyze_with_numpy(students_df)

    pandas_result, ranking = analyze_with_pandas(students_df)

    create_reports(pandas_result, ranking)

    csv_operations()

    print("\nThe project has finished successfully.")
    print("Keep the Python file, all CSV files, and execution screenshots.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nThe program was interrupted by the user.")
