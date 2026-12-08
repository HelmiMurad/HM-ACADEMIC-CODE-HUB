import os
import cv2
import numpy as np


def analyze_retinal_image(image_path: str, output_dir: str = "outputs") -> dict:
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found at path: {image_path}")

    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("Unable to read image. Ensure a valid image file is provided.")

    os.makedirs(output_dir, exist_ok=True)

    height, width, channels = image.shape

    _, green_channel, _ = cv2.split(image)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced_green = clahe.apply(green_channel)

    blurred = cv2.GaussianBlur(enhanced_green, (5, 5), 0)
    vessels_highlight = cv2.adaptiveThreshold(
        blurred,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        blockSize=15,
        C=4,
    )

    mean_intensity = float(np.mean(enhanced_green))
    std_intensity = float(np.std(enhanced_green))
    highlighted_ratio = float(np.count_nonzero(vessels_highlight) / vessels_highlight.size) * 100.0

    enhanced_path = os.path.join(output_dir, "enhanced_green_clahe.png")
    vessels_path = os.path.join(output_dir, "vessels_candidate_mask.png")
    cv2.imwrite(enhanced_path, enhanced_green)
    cv2.imwrite(vessels_path, vessels_highlight)

    results = {
        "image_path": image_path,
        "dimensions": f"{width}x{height}",
        "channels": channels,
        "mean_intensity_after_clahe": round(mean_intensity, 2),
        "std_intensity_after_clahe": round(std_intensity, 2),
        "highlighted_area_percentage": round(highlighted_ratio, 2),
        "enhanced_image_saved_to": enhanced_path,
        "vessels_mask_saved_to": vessels_path,
    }

    report_path = os.path.join(output_dir, "analysis_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("=== Retinal Image Analysis Report (Academic Prototype) ===\n")
        for key, value in results.items():
            f.write(f"{key}: {value}\n")
        f.write("\nNote: This project is for academic and educational purposes only and is not a medical diagnostic tool.\n")

    return results


if __name__ == "__main__":
    sample_image = "sample_retinal.jpg"

    if os.path.exists(sample_image):
        summary = analyze_retinal_image(sample_image)
        print("Analysis completed successfully. Summary:")
        for k, v in summary.items():
            print(f"- {k}: {v}")
    else:
        print(
            f"Warning: Place a sample image named '{sample_image}' next to this script and run again."
  )
  
