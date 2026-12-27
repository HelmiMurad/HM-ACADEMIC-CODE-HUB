# SMART EXPERT

**Intelligent Diagnosis & Decision Support System**  
**نظام التشخيص ودعم القرار الذكي**

SMART EXPERT is a desktop expert-system application built with Python and Tkinter. It demonstrates a knowledge base, facts, IF–THEN rules, forward chaining, backward chaining, explanations, suggested actions, and diagnostic history.

SMART EXPERT تطبيق مكتبي بلغة Python وواجهة Tkinter. يوضح مفاهيم قاعدة المعرفة والحقائق والقواعد ومحرك الاستنتاج الأمامي والخلفي، ويعرض تفسير النتائج والحلول المقترحة وسجل التشخيصات.

## Domains | المجالات

- **Car diagnosis | تشخيص السيارات:** battery, starting, cooling, brakes, oil warning, tire pressure, and wheel balance.
- **Computer diagnosis | تشخيص الكمبيوتر:** storage, power, RAM, cooling, drivers, startup load, and charging.
- **Network diagnosis | تشخيص الشبكات:** router power, congestion, latency, packet loss, DNS, and device-specific connectivity.

## Highlights | أبرز الخصائص

- Bilingual symptom labels and diagnostic result descriptions (Arabic / English).
- Expanded knowledge base with additional rules and symptom combinations.
- Action-oriented recommendations attached to diagnostic conclusions.
- Reusable inference engine with forward and backward chaining.
- Knowledge-base structural validation and automated unit tests.
- Local diagnostic history stored in `history.json`.

## Requirements | المتطلبات

- Python 3.10 or newer.
- Tkinter (included with most standard Python installations; on some Linux distributions install the system `python3-tk` package).
- No third-party Python packages are required.

## Run | التشغيل

```bash
python main.py
```

## Test | الاختبار

```bash
python -m unittest discover -s tests -v
```

## Project structure | هيكل المشروع

```text
SMART-EXPERT/
├── main.py                  # Desktop interface and knowledge base
├── inference_engine.py      # Forward/backward inference and validation
├── history.json             # Local diagnostic history
├── tests/
│   └── test_inference_engine.py
├── docs/
│   └── PROJECT_OVERVIEW.md
├── README.md
├── pyproject.toml
└── .gitignore
```

## Important note | تنبيه مهم

The confidence values are rule-based heuristic scores for demonstration. They are **not** statistically calibrated probabilities and do not replace professional inspection. Vehicle, electrical, and hardware recommendations should be followed safely and verified by a qualified technician when appropriate.

قيم الثقة مؤشرات إرشادية مرتبطة بالقواعد وليست احتمالات إحصائية معايرة، ولا تغني عن الفحص المتخصص. يجب التعامل مع أعطال السيارات والكهرباء والأجهزة بحذر والاستعانة بفني مؤهل عند الحاجة.

## Academic project | المشروع الأكاديمي

Developed as an educational expert-systems project to demonstrate knowledge representation and rule-based reasoning.
