import math
import cv2
import numpy as np


class HandGestureDetector:
    """كلاس لكشف اليد وحساب عدد الأصابع المفتوحة وتصنيف الحركة باستخدام OpenCV."""

    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.cap = None

    def start_camera(self):
        """تشغيل كاميرا الجهاز."""
        if self.cap is None or not self.cap.isOpened():
            self.cap = cv2.VideoCapture(self.camera_index)
        return self.cap.isOpened()

    def stop_camera(self):
        """إيقاف الكاميرا وتحرير الموارد."""
        if self.cap is not None and self.cap.isOpened():
            self.cap.release()
            self.cap = None

    def _segment_hand(self, frame_bgr):
        """
        استخلاص قناع اليد عبر تحويل الصورة إلى YCrCb و HSV
        لتحمل تغيرات الإضاءة قدر الإمكان.
        """
        blurred = cv2.GaussianBlur(frame_bgr, (7, 7), 0)

        ycrcb = cv2.cvtColor(blurred, cv2.COLOR_BGR2YCrCb)
        min_ycrcb = np.array([0, 133, 77], dtype=np.uint8)
        max_ycrcb = np.array([255, 173, 127], dtype=np.uint8)
        mask_ycrcb = cv2.inRange(ycrcb, min_ycrcb, max_ycrcb)

        hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
        min_hsv = np.array([0, 25, 50], dtype=np.uint8)
        max_hsv = np.array([25, 255, 255], dtype=np.uint8)
        mask_hsv = cv2.inRange(hsv, min_hsv, max_hsv)

        mask = cv2.bitwise_and(mask_ycrcb, mask_hsv)

        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        mask = cv2.dilate(mask, kernel, iterations=1)

        return mask

    def _count_fingers_from_contour(self, contour, annotated_frame):
        """
        حساب عدد الأصابع المرفوعة بناءً على زوايا الانحناء (Convexity Defects)
        بين أطراف الأصابع والوديان بينها.
        """
        hull_indices = cv2.convexHull(contour, returnPoints=False)
        if hull_indices is None or len(hull_indices) < 3:
            return 0

        defects = cv2.convexityDefects(contour, hull_indices)
        if defects is None or len(defects) == 0:
            return 0

        finger_gaps = 0

        for i in range(len(defects)):
            row = defects[i].ravel()
            if len(row) < 4:
                continue

            s, e, f, depth = int(row[0]), int(row[1]), int(row[2]), float(row[3])
            if s < 0 or e < 0 or f < 0:
                continue
            if s >= len(contour) or e >= len(contour) or f >= len(contour):
                continue

            start = tuple(contour[s][0])
            end = tuple(contour[e][0])
            far = tuple(contour[f][0])

            depth_px = depth / 256.0
            if depth_px < 18:
                continue

            a = math.dist(start, end)
            b = math.dist(start, far)
            c = math.dist(end, far)

            if b * c == 0:
                continue

            cos_angle = (b ** 2 + c ** 2 - a ** 2) / (2 * b * c)
            cos_angle = max(-1.0, min(1.0, cos_angle))
            angle_deg = math.degrees(math.acos(cos_angle))

            if angle_deg <= 85:
                finger_gaps += 1
                cv2.circle(annotated_frame, far, 5, (0, 255, 255), -1)
                cv2.line(annotated_frame, start, far, (255, 200, 0), 2)
                cv2.line(annotated_frame, end, far, (255, 200, 0), 2)

        if finger_gaps == 0:
            return 0

        return min(5, finger_gaps + 1)

    def _classify_gesture(self, finger_count):
        """تصنيف الحركة بناءً على عدد الأصابع."""
        if finger_count == 0:
            return "قبضة مغلقة (Fist)", 0
        if finger_count == 1:
            return "إشارة إصبع واحد (One / Point)", 1
        if finger_count == 2:
            return "إشارة إصبعين / سلام (Two / Peace)", 2
        if finger_count == 3:
            return "إشارة ثلاثة أصابع (Three)", 3
        if finger_count == 4:
            return "إشارة أربعة أصابع (Four)", 4
        return "كف مفتوح (Open Palm)", 5

    def process_frame(self):
        """
        قراءة إطار من الكاميرا، كشف اليد، رسم الحدود، وإرجاع:
        (frame_bgr, gesture_label, finger_count, hand_detected)
        """
        if self.cap is None or not self.cap.isOpened():
            return None, "الكاميرا متوقفة", 0, False

        ret, frame = self.cap.read()
        if not ret or frame is None:
            return None, "تعذر قراءة الصورة من الكاميرا", 0, False

        frame = cv2.flip(frame, 1)
        mask = self._segment_hand(frame)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        gesture_label = "لا توجد يد ظاهرة"
        finger_count = 0
        hand_detected = False

        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest_contour)

            if area > 4500:
                hand_detected = True
                x, y, w, h = cv2.boundingRect(largest_contour)

                cv2.rectangle(frame, (x, y), (x + w, y + h), (56, 189, 248), 2)
                cv2.drawContours(frame, [largest_contour], -1, (74, 222, 128), 2)

                hull_points = cv2.convexHull(largest_contour)
                cv2.drawContours(frame, [hull_points], -1, (250, 204, 21), 1)

                finger_count = self._count_fingers_from_contour(largest_contour, frame)
                gesture_label, finger_count = self._classify_gesture(finger_count)

        return frame, gesture_label, finger_count, hand_detected

    def __del__(self):
        self.stop_camera()