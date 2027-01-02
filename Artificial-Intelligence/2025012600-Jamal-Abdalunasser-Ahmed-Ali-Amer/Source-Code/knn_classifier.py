# الطالب: جمال عبدالناصر احمد علي عامر
# الرقم الجامعي: 2025012600
# المقرر: الذكاء الاصطناعي
# المشروع: 19 - نظام تصنيف البيانات باستخدام خوارزمية KNN

import math
from collections import Counter


def euclidean_distance(point1, point2):
    # حساب المسافة الإقليدية بين نقطتين
    total = 0.0
    for i in range(len(point1)):
        total += (point1[i] - point2[i]) ** 2
    return math.sqrt(total)


def knn_predict(train_data, train_labels, test_point, k=3):
    distances = []
    for features, label in zip(train_data, train_labels):
        dist = euclidean_distance(features, test_point)
        distances.append((dist, label))

    # ترتيب المسافات من الأصغر إلى الأكبر واختيار أقرب K جيران
    distances.sort(key=lambda item: item[0])
    nearest_labels = [label for _, label in distances[:k]]

    # التصويت بالأغلبية لتحديد الفئة
    most_common_label = Counter(nearest_labels).most_common(1)[0][0]
    return most_common_label


if __name__ == "__main__":
    # بيانات تدريب تجريبية [الميزة 1، الميزة 2]
    X_train = [
        [1.0, 2.0],
        [1.5, 1.8],
        [5.0, 8.0],
        [6.0, 9.0],
        [1.2, 0.8],
        [5.5, 7.5],
    ]
    y_train = ["Class_A", "Class_A", "Class_B", "Class_B", "Class_A", "Class_B"]

    k_value = 3
    sample = [2.0, 2.2]
    prediction = knn_predict(X_train, y_train, sample, k=k_value)

    print(f"العينة الجديدة: {sample}")
    print(f"قيمة K: {k_value}")
    print(f"التصنيف المتوقع: {prediction}")
