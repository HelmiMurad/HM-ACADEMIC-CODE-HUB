from datetime import datetime

SAMPLE_FILES = [
    {"name": "main.py", "path": "/project/main.py", "extension": ".py", "size_kb": 4.2},
    {"name": "notes.txt", "path": "/project/notes.txt", "extension": ".txt", "size_kb": 1.5},
    {"name": "report.pdf", "path": "/project/docs/report.pdf", "extension": ".pdf", "size_kb": 120.0},
    {"name": "logo.png", "path": "/project/assets/logo.png", "extension": ".png", "size_kb": 35.8},
    {"name": "script.py", "path": "/project/scripts/script.py", "extension": ".py", "size_kb": 2.9},
]


def discover_files(files_pool, extension=None):
    if not extension:
        return files_pool

    ext_filter = extension.strip().lower()
    if not ext_filter.startswith("."):
        ext_filter = "." + ext_filter

    return [f for f in files_pool if f["extension"].lower() == ext_filter]


def display_results(files_list):
    if not files_list:
        print("\n⚠️ لم يتم العثور على ملفات مطابقة.")
        return

    print(f"\n✅ تم اكتشاف {len(files_list)} ملف:")
    print("-" * 50)
    total_kb = 0

    for i, item in enumerate(files_list, start=1):
        total_kb += item["size_kb"]
        print(f"{i}. {item['name']} | {item['extension']} | {item['size_kb']} KB")
        print(f"   المسار: {item['path']}")

    print("-" * 50)
    print(f"📦 إجمالي الحجم: {round(total_kb, 2)} KB")


def build_report(files_list):
    lines = [
        "تقرير نظام اكتشاف الملفات",
        f"التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"عدد الملفات: {len(files_list)}",
        "-" * 40,
    ]
    for i, item in enumerate(files_list, start=1):
        lines.append(f"{i}. {item['name']} ({item['extension']}) - {item['size_kb']} KB -> {item['path']}")
    return "\n".join(lines)


def main():
    print("=== نظام اكتشاف الملفات ===")
    ext = input("أدخل امتداداً للتصفية (مثال: .py) أو اضغط Enter للكل: ").strip()

    results = discover_files(SAMPLE_FILES, ext if ext else None)
    display_results(results)

    save = input("\nهل تريد عرض التقرير؟ (y/n): ").strip().lower()
    if save == "y":
        print("\n" + build_report(results))


main()
Add file discovery system - Abdulmalik Saad 
