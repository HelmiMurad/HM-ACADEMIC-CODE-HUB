import math
from collections import Counter


DEFAULT_DATASET = [
    {
        "label": "جزر",
        "category": "خضروات",
        "vitamin_a": 95.0,
        "vitamin_c": 12.0,
        "vitamin_d": 0.0,
        "calcium": 33.0,
        "iron": 18.0,
        "benefit": "يدعم صحة النظر وحماية شبكية العين وتقوية المناعة",
    },
    {
        "label": "سبانخ",
        "category": "خضروات",
        "vitamin_a": 90.0,
        "vitamin_c": 45.0,
        "vitamin_d": 0.0,
        "calcium": 99.0,
        "iron": 65.0,
        "benefit": "يعزز صحة العين وتكوين الدم وقوة العظام",
    },
    {
        "label": "قرع (يقطين)",
        "category": "خضروات",
        "vitamin_a": 85.0,
        "vitamin_c": 22.0,
        "vitamin_d": 0.0,
        "calcium": 21.0,
        "iron": 25.0,
        "benefit": "غني بالبيتا كاروتين لصحة الرؤية وحماية الخلايا",
    },
    {
        "label": "برتقال",
        "category": "فواكه",
        "vitamin_a": 25.0,
        "vitamin_c": 92.0,
        "vitamin_d": 0.0,
        "calcium": 40.0,
        "iron": 10.0,
        "benefit": "يقوي المناعة ويحفز إنتاج الكولاجين ومضادات الأكسدة",
    },
    {
        "label": "جوافة",
        "category": "فواكه",
        "vitamin_a": 30.0,
        "vitamin_c": 98.0,
        "vitamin_d": 0.0,
        "calcium": 18.0,
        "iron": 15.0,
        "benefit": "نسبة عالية من فيتامين C لدعم المناعة وتجديد الأنسجة",
    },
    {
        "label": "كيوي",
        "category": "فواكه",
        "vitamin_a": 18.0,
        "vitamin_c": 85.0,
        "vitamin_d": 0.0,
        "calcium": 34.0,
        "iron": 20.0,
        "benefit": "يحسن الهضم ويدعم الاستجابة المناعية وصحة البشرة",
    },
    {
        "label": "فطر مدعم",
        "category": "خضروات",
        "vitamin_a": 5.0,
        "vitamin_c": 10.0,
        "vitamin_d": 88.0,
        "calcium": 12.0,
        "iron": 28.0,
        "benefit": "يمد الجسم بفيتامين D للمساعدة في امتصاص الكالسيوم وصحة العظام",
    },
    {
        "label": "عصير برتقال مدعم",
        "category": "فواكه",
        "vitamin_a": 20.0,
        "vitamin_c": 80.0,
        "vitamin_d": 75.0,
        "calcium": 70.0,
        "iron": 12.0,
        "benefit": "يجمع بين فيتامين C وD والكالسيوم لدعم العظام والمناعة",
    },
    {
        "label": "كرنب أجعد (كيل)",
        "category": "خضروات",
        "vitamin_a": 88.0,
        "vitamin_c": 78.0,
        "vitamin_d": 0.0,
        "calcium": 85.0,
        "iron": 55.0,
        "benefit": "يوفر معادن قوية للعظام وفيتامينات ومضادات أكسدة",
    },
    {
        "label": "تين",
        "category": "فواكه",
        "vitamin_a": 15.0,
        "vitamin_c": 14.0,
        "vitamin_d": 0.0,
        "calcium": 65.0,
        "iron": 35.0,
        "benefit": "يدعم كثافة العظام وتوازن المعادن وصحة الجهاز الهضمي",
    },
]


NUTRIENT_KEYS = {
    "فيتامين A": "vitamin_a",
    "فيتامين C": "vitamin_c",
    "فيتامين D": "vitamin_d",
    "الكالسيوم": "calcium",
    "الحديد": "iron",
}


def _slugify_key(name: str, existing_keys: set[str]) -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() else "_" for ch in name).strip("_")
    base_key = cleaned if cleaned else "nutrient"
    candidate = base_key
    counter = 1
    while candidate in existing_keys:
        counter += 1
        candidate = f"{base_key}_{counter}"
    return candidate


def register_nutrient(
    dataset: list[dict],
    nutrient_keys: dict[str, str],
    arabic_name: str,
    default_value: float = 0.0,
) -> str:
    clean_name = arabic_name.strip()
    if not clean_name:
        raise ValueError("Nutrient name cannot be empty.")
    if clean_name in nutrient_keys:
        raise ValueError("Nutrient already exists.")

    key = _slugify_key(clean_name, set(nutrient_keys.values()))
    nutrient_keys[clean_name] = key

    for item in dataset:
        item[key] = float(default_value)

    return key


def build_feature_vector(item: dict, nutrient_keys: dict[str, str]) -> list[float]:
    return [float(item.get(key, 0.0)) for key in nutrient_keys.values()]


def euclidean_distance(v1: list[float], v2: list[float]) -> float:
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(v1, v2)))


def recommend_by_nutrient(
    dataset: list[dict],
    nutrient_name: str,
    k: int = 3,
    nutrient_keys: dict[str, str] | None = None,
) -> dict:
    active_keys = nutrient_keys if nutrient_keys is not None else NUTRIENT_KEYS
    if not dataset:
        raise ValueError("Dataset is empty.")
    if nutrient_name not in active_keys:
        raise ValueError("Unsupported nutrient selection.")
    if k < 1 or k > len(dataset):
        raise ValueError(f"K must be between 1 and {len(dataset)}.")

    field = active_keys[nutrient_name]

    ranked_items = sorted(
        dataset,
        key=lambda item: float(item.get(field, 0.0)),
        reverse=True,
    )

    top_item = ranked_items[0]
    target_vector = build_feature_vector(top_item, active_keys)

    neighbors_with_distance = []
    for item in dataset:
        dist = round(
            euclidean_distance(target_vector, build_feature_vector(item, active_keys)),
            2,
        )
        neighbors_with_distance.append({**item, "distance": dist})

    knn_neighbors = sorted(
        neighbors_with_distance,
        key=lambda x: x["distance"],
    )[:k]

    votes = Counter(item["category"] for item in knn_neighbors)
    dominant_category = votes.most_common(1)[0][0]

    formatted_ranked = [
        {
            **item,
            "distance": round(
                euclidean_distance(target_vector, build_feature_vector(item, active_keys)),
                2,
            ),
        }
        for item in ranked_items
    ]

    return {
        "nutrient_name": nutrient_name,
        "dominant_category": dominant_category,
        "top_item": top_item["label"],
        "ranked_items": formatted_ranked,
        "knn_neighbors": knn_neighbors,
    }