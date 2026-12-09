import math
from collections import Counter

# Clinical dataset: [Age, BP (0=LOW, 1=NORMAL, 2=HIGH), Cholesterol (0=NORMAL, 1=HIGH), Na_to_K, Drug]
DATASET = [
    [23, 2, 1, 25.355, "Drug Y"],
    [47, 0, 1, 13.093, "Drug C"],
    [47, 0, 1, 10.114, "Drug C"],
    [28, 1, 1, 7.798, "Drug X"],
    [61, 0, 1, 18.043, "Drug Y"],
    [22, 1, 1, 8.607, "Drug X"],
    [49, 1, 1, 16.275, "Drug Y"],
    [41, 0, 1, 11.037, "Drug C"],
    [60, 1, 1, 15.171, "Drug Y"],
    [43, 0, 0, 19.368, "Drug Y"],
    [47, 0, 1, 11.767, "Drug C"],
    [34, 2, 0, 19.199, "Drug Y"],
    [43, 0, 1, 15.376, "Drug Y"],
    [74, 0, 1, 20.942, "Drug Y"],
    [50, 1, 1, 12.703, "Drug X"],
    [16, 2, 0, 15.516, "Drug Y"],
    [69, 0, 0, 11.455, "Drug X"],
    [43, 2, 1, 13.972, "Drug A"],
    [23, 0, 1, 7.298, "Drug C"],
    [32, 2, 0, 25.974, "Drug Y"],
    [57, 0, 0, 19.128, "Drug Y"],
    [63, 1, 1, 25.917, "Drug Y"],
    [47, 0, 0, 30.568, "Drug Y"],
    [48, 0, 1, 15.036, "Drug Y"],
    [33, 0, 1, 33.486, "Drug Y"],
    [28, 2, 0, 18.809, "Drug Y"],
    [31, 2, 1, 30.366, "Drug Y"],
    [49, 1, 0, 9.381, "Drug X"],
    [39, 0, 0, 22.697, "Drug Y"],
    [45, 0, 1, 17.951, "Drug Y"],
    [18, 1, 0, 8.750, "Drug X"],
    [74, 2, 1, 9.567, "Drug B"],
    [49, 0, 0, 11.014, "Drug X"],
    [65, 2, 0, 31.876, "Drug Y"],
    [53, 1, 1, 14.133, "Drug X"],
    [46, 1, 0, 7.285, "Drug X"],
    [32, 2, 0, 9.445, "Drug A"],
    [39, 0, 0, 13.938, "Drug X"],
    [39, 1, 0, 9.709, "Drug X"],
    [15, 1, 1, 9.084, "Drug X"],
    [73, 1, 1, 19.221, "Drug Y"],
    [58, 2, 0, 14.239, "Drug B"],
    [50, 1, 0, 15.790, "Drug Y"],
    [23, 1, 1, 12.260, "Drug X"],
    [50, 1, 0, 12.295, "Drug X"],
    [66, 1, 0, 8.107, "Drug X"],
    [37, 2, 1, 13.091, "Drug A"],
    [68, 0, 1, 10.291, "Drug C"],
    [23, 1, 0, 31.686, "Drug Y"],
    [28, 0, 1, 19.796, "Drug Y"],
    [58, 2, 1, 19.416, "Drug Y"],
    [67, 1, 0, 10.898, "Drug X"],
    [62, 0, 0, 27.183, "Drug Y"],
    [24, 2, 0, 18.457, "Drug Y"],
    [68, 2, 0, 10.189, "Drug B"],
    [26, 0, 1, 14.160, "Drug C"],
    [65, 2, 0, 11.340, "Drug B"],
    [40, 2, 1, 27.826, "Drug Y"],
    [60, 1, 0, 10.091, "Drug X"],
    [34, 2, 1, 18.703, "Drug Y"]
]


def normalize_features(data):
    """Normalize numerical features to [0, 1] scale."""
    num_features = len(data[0]) - 1
    mins = [min(row[i] for row in data) for i in range(num_features)]
    maxs = [max(row[i] for row in data) for i in range(num_features)]

    normalized = []
    for row in data:
        norm_row = []
        for i in range(num_features):
            denom = maxs[i] - mins[i]
            val = (row[i] - mins[i]) / denom if denom != 0 else 0.0
            norm_row.append(val)
        norm_row.append(row[-1])
        normalized.append(norm_row)
    return normalized, mins, maxs


def normalize_sample(sample, mins, maxs):
    """Normalize a single patient sample using dataset min/max bounds."""
    norm_sample = []
    for i in range(len(sample)):
        denom = maxs[i] - mins[i]
        val = (sample[i] - mins[i]) / denom if denom != 0 else 0.0
        norm_sample.append(val)
    return norm_sample


def euclidean_distance(p1, p2):
    """Calculate Euclidean distance between two feature vectors."""
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(p1, p2)))


def knn_predict(train_data, test_sample, k=5):
    """Predict drug response class using K-Nearest Neighbors."""
    distances = []
    for row in train_data:
        dist = euclidean_distance(row[:-1], test_sample)
        distances.append((dist, row[-1]))

    distances.sort(key=lambda x: x[0])
    k_nearest = [label for _, label in distances[:k]]
    most_common = Counter(k_nearest).most_common(1)[0]
    predicted_drug = most_common[0]
    confidence = (most_common[1] / k) * 100
    return predicted_drug, confidence


def evaluate_model(data, k=5):
    """Evaluate model accuracy using Leave-One-Out Cross-Validation."""
    norm_data, _, _ = normalize_features(data)
    correct = 0
    for i in range(len(norm_data)):
        train_set = norm_data[:i] + norm_data[i + 1:]
        test_features = norm_data[i][:-1]
        actual_label = norm_data[i][-1]
        pred, _ = knn_predict(train_set, test_features, k=k)
        if pred == actual_label:
            correct += 1
    return (correct / len(norm_data)) * 100


def main():
    print("=" * 55)
    print("   PATIENT DRUG RESPONSE PREDICTION SYSTEM (AI)")
    print("=" * 55)

    k_neighbors = 5
    accuracy = evaluate_model(DATASET, k=k_neighbors)
    print(f"Model Algorithm : K-Nearest Neighbors (K={k_neighbors})")
    print(f"Dataset Size    : {len(DATASET)} Clinical Patient Records")
    print(f"Model Accuracy  : {accuracy:.2f}%\n")

    norm_data, mins, maxs = normalize_features(DATASET)

    # Example prediction
    sample_patient = [35, 2, 1, 13.5]  # Age=35, BP=HIGH, Chol=HIGH, Na_to_K=13.5
    norm_sample = normalize_sample(sample_patient, mins, maxs)
    drug, conf = knn_predict(norm_data, norm_sample, k=k_neighbors)

    print("--- Sample Clinical Prediction ---")
    print("Patient Profile : Age=35, BP=HIGH, Cholesterol=HIGH, Na_to_K=13.5")
    print(f"Predicted Drug  : {drug} (Confidence: {conf:.0f}%)\n")

    # Interactive test mode
    choice = input("Do you want to test a custom patient? (y/n): ").strip().lower()
    if choice == "y":
        try:
            age = float(input("Enter Patient Age (15-80): "))
            bp = int(input("Enter Blood Pressure (0=LOW, 1=NORMAL, 2=HIGH): "))
            chol = int(input("Enter Cholesterol (0=NORMAL, 1=HIGH): "))
            na_k = float(input("Enter Na_to_K Ratio (e.g., 14.5): "))

            user_sample = normalize_sample([age, bp, chol, na_k], mins, maxs)
            pred_drug, pred_conf = knn_predict(norm_data, user_sample, k=k_neighbors)
            print(f"\nRecommended Drug Response: {pred_drug} (Confidence: {pred_conf:.0f}%)")
        except ValueError:
            print("Invalid numeric input. Please enter valid numbers.")


if __name__ == "__main__":
    main()
