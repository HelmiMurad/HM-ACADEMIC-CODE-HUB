# Project Overview | نظرة عامة على المشروع

## 1. System architecture | معمارية النظام

1. **User Interface:** Tkinter pages for selecting a domain, entering symptoms, reviewing results, and viewing history.
2. **Knowledge Base:** facts and IF–THEN rules grouped into car, computer, and network domains.
3. **Inference Engine:** reusable forward-chaining and backward-chaining functions in `inference_engine.py`.
4. **Explanation & Solution Layer:** each fired rule explains the symptom relationship; the solution guide provides next steps in Arabic and English.
5. **History:** diagnostic sessions are stored locally in JSON.

## 2. Reasoning methods | طرق الاستنتاج

- **Forward Chaining:** starts from user-selected facts, repeatedly applies rules whose conditions are satisfied, and adds new conclusions until no more conclusions can be inferred.
- **Backward Chaining:** starts from target conclusions and recursively checks whether their conditions can be proven from user facts and other rules.

## 3. Safety and limitations | السلامة والحدود

The system is an educational decision-support prototype. Its rule coverage is finite, its confidence scores are heuristic, and it may not identify every real-world fault. A missing diagnosis does not prove that no fault exists. High-risk symptoms require stopping use safely and consulting a qualified professional.

## 4. Extension ideas | أفكار للتطوير المستقبلي

- Add a knowledge-base editor with validation.
- Export a diagnosis report to PDF.
- Add tests for each domain rule and regression scenarios.
- Add optional language selection and accessibility settings.
- Add evidence weighting only after defining a documented and testable methodology.
