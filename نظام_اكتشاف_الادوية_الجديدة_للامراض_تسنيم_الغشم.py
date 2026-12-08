"""
Project Title: New Drug Discovery System for Diseases
Prepared by: Tasneem Al-Ghashm
Course: Algorithms
Description:
An algorithmic Python system for discovering and ranking candidate drugs
for specific diseases by filtering unsafe/incompatible compounds, sorting
candidates by efficacy score using Merge Sort, and searching quickly using
Binary Search.
"""


class DrugCandidate:
    """يمثل مركباً دوائياً مرشحاً لعلاج مرض معين."""

    def __init__(self, drug_id, name, target_disease, efficacy_score, toxicity_level):
        self.drug_id = drug_id
        self.name = name
        self.target_disease = target_disease
        self.efficacy_score = efficacy_score  # درجة الفعالية المتوقعة (0 إلى 100)
        self.toxicity_level = toxicity_level    # مستوى السمية (أقل أفضل، من 0 إلى 10)
        self.priority_score = self.calculate_priority()

    def calculate_priority(self):
        """
        حساب درجة الأولوية النهائية للمرشح الدوائي بناءً على الفعالية
        وخصم أثر السمية الجانبية.
        """
        toxicity_penalty = self.toxicity_level * 3.5
        return round(max(0.0, self.efficacy_score - toxicity_penalty), 2)

    def __repr__(self):
        return (
            f"[{self.drug_id}] {self.name} | "
            f"Disease: {self.target_disease} | "
            f"Efficacy: {self.efficacy_score} | "
            f"Toxicity: {self.toxicity_level} | "
            f"Priority: {self.priority_score}"
        )


def filter_candidates_for_disease(candidates, disease_name, max_toxicity=6.0):
    """
    خوارزمية التصفية والبحث الخطي (Linear Filtering):
    تختار المركبات المخصصة للمرض المطلوب والتي سميتها ضمن الحد الآمن.
    التعقيد الزمني: O(n)
    """
    filtered = []
    for item in candidates:
        same_disease = item.target_disease.strip().lower() == disease_name.strip().lower()
        is_safe = item.toxicity_level <= max_toxicity
        if same_disease and is_safe:
            filtered.append(item)
    return filtered


def merge_sort_by_priority(candidates):
    """
    خوارزمية الترتيب بالدمج (Merge Sort):
    ترتب المرشحين الدوائيين تنازلياً حسب درجة الأولوية (Priority Score).
    التعقيد الزمني: O(n log n)
    """
    if len(candidates) <= 1:
        return candidates

    mid = len(candidates) // 2
    left_half = merge_sort_by_priority(candidates[:mid])
    right_half = merge_sort_by_priority(candidates[mid:])

    return merge_descending(left_half, right_half)


def merge_descending(left, right):
    """دمج قائمتين مرتبتين تنازلياً حسب Priority Score."""
    merged = []
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i].priority_score >= right[j].priority_score:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    while i < len(left):
        merged.append(left[i])
        i += 1

    while j < len(right):
        merged.append(right[j])
        j += 1

    return merged


def binary_search_by_id(sorted_candidates_by_id, target_id):
    """
    خوارزمية البحث الثنائي (Binary Search):
    تبحث عن مركب دوائي برقم المعرف (ID) في قائمة مرتبة تصاعدياً حسب ID.
    التعقيد الزمني: O(log n)
    """
    low = 0
    high = len(sorted_candidates_by_id) - 1

    while low <= high:
        mid = (low + high) // 2
        current_id = sorted_candidates_by_id[mid].drug_id

        if current_id == target_id:
            return sorted_candidates_by_id[mid]
        elif current_id < target_id:
            low = mid + 1
        else:
            high = mid - 1

    return None


def display_list(title, items):
    print(f"\n--- {title} ---")
    if not items:
        print("لا توجد مركبات مطابقة.")
        return
    for idx, item in enumerate(items, start=1):
        print(f"{idx}. {item}")


def run_drug_discovery():
    candidates = [
        DrugCandidate(204, "NeuroGuard-1", "Alzheimer", 88.0, 2.0),
        DrugCandidate(201, "CuraVir-X", "Viral Infection", 91.5, 1.5),
        DrugCandidate(207, "OncoClear-9", "Cancer", 86.0, 7.5),       # سمية عالية
        DrugCandidate(202, "NeuroCalm-4", "Alzheimer", 82.0, 2.5),
        DrugCandidate(205, "CardioEase-2", "Hypertension", 89.0, 1.0),
        DrugCandidate(203, "NeuroShield-8", "Alzheimer", 92.0, 3.0),
        DrugCandidate(206, "CuraVir-Pro", "Viral Infection", 85.0, 2.0),
    ]

    print("==========================================================")
    print("        نظام اكتشاف الأدوية الجديدة للأمراض (Drug Discovery)")
    print("==========================================================")

    display_list("جميع المركبات الدوائية المرشحة في قاعدة البيانات", candidates)

    # 1. التصفية حسب المرض والسمية الآمنة
    target_disease = "Alzheimer"
    safe_for_disease = filter_candidates_for_disease(candidates, target_disease)
    display_list(f"المرشحون الآمنون لمرض ({target_disease}) - Linear Filtering", safe_for_disease)

    # 2. ترتيب المرشحين تنازلياً حسب الأولوية باستخدام Merge Sort
    ranked_drugs = merge_sort_by_priority(safe_for_disease)
    display_list(f"ترتيب الأدوية المرشحة لمرض ({target_disease}) - Merge Sort", ranked_drugs)

    if ranked_drugs:
        top_drug = ranked_drugs[0]
        print(f"\n★ أفضل دواء مرشح مبدئياً لمرض {target_disease}: {top_drug.name} (Priority: {top_drug.priority_score})")

    # 3. البحث الثنائي عن مركب برقم ID
    sorted_by_id = sorted(candidates, key=lambda x: x.drug_id)
    search_id = 205
    result = binary_search_by_id(sorted_by_id, search_id)
    print(f"\nنتيجة البحث الثنائي عن المركب ذي المعرف [{search_id}]:")
    print(result if result else "لم يتم العثور على المركب.")


if __name__ == "__main__":
    run_drug_discovery()
