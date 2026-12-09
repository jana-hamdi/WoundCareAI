
import cv2
import numpy as np

crop = cv2.imread("outputs/debug_coin_crop.jpg")

# Roboflow prediction from the previous run
x, y = 541.0, 879.5
width, height = 338.0, 331.0

image_w, image_h = 1280, 1049

x1 = int(x - width / 2)
y1 = int(y - height / 2)

pad_x = int(width * 0.25)
pad_y = int(height * 0.25)

crop_x1 = max(0, x1 - pad_x)
crop_y1 = max(0, y1 - pad_y)

expected_x = x - crop_x1
expected_y = y - crop_y1

gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
blurred = cv2.GaussianBlur(gray, (5, 5), 1.2)
edges = cv2.Canny(blurred, 40, 100)

contours, _ = cv2.findContours(
    edges,
    cv2.RETR_LIST,
    cv2.CHAIN_APPROX_NONE
)

print("Total contours:", len(contours))
print("Expected center:", expected_x, expected_y)
print("\nLargest contour candidates:\n")

results = []

for contour in contours:
    if len(contour) < 5:
        continue

    area = cv2.contourArea(contour)

    if area <= 0:
        continue

    ellipse = cv2.fitEllipse(contour)
    (cx, cy), (a1, a2), angle = ellipse

    major = max(a1, a2)
    minor = min(a1, a2)

    distance = np.sqrt(
        (cx - expected_x) ** 2 +
        (cy - expected_y) ** 2
    )

    ellipse_area = np.pi * major * minor / 4

    if ellipse_area <= 0 or major <= 0 or minor <= 0:
     continue

    fill_ratio = area / ellipse_area

    results.append({
        "points": len(contour),
        "area": round(area, 1),
        "major": round(major, 1),
        "minor": round(minor, 1),
        "distance": round(distance, 1),
        "fill_ratio": round(fill_ratio, 3)
    })

results.sort(key=lambda item: item["area"], reverse=True)

for item in results[:15]:
    print(item)

# Draw the strongest centered circular candidates
debug_image = crop.copy()

for contour in contours:
    if len(contour) < 5:
        continue

    ellipse = cv2.fitEllipse(contour)
    (cx, cy), (a1, a2), angle = ellipse

    major = max(a1, a2)
    minor = min(a1, a2)

    distance = np.sqrt(
        (cx - expected_x) ** 2 +
        (cy - expected_y) ** 2
    )

    if (
      290 <= major <= 330
      and 280 <= minor <= 330
        and distance < 25
    ):
        cv2.ellipse(
            debug_image,
            ellipse,
            (0, 255, 0),
            2
        )

cv2.imwrite(
    "outputs/debug_coin_ellipse.jpg",
    debug_image
)

print("\nEllipse visualization saved!")
