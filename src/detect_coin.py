
import cv2
from pathlib import Path


IMAGE_PATH = Path("data/sample_coin.jpg")


def detect_coin(image_path):

    image = cv2.imread(str(image_path))

    if image is None:
        raise FileNotFoundError(
            f"Cannot read image: {image_path}"
        )

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    gray = cv2.GaussianBlur(
        gray,
        (9, 9),
        2
    )

    circles = cv2.HoughCircles(
        gray,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=100,
        param1=100,
        param2=35,
        minRadius=30,
        maxRadius=300
    )

    if circles is None:
        print("No coin detected.")
        return

    circles = circles[0]

    # Select the strongest candidate for this single-coin test
    x, y, radius = max(
        circles,
        key=lambda c: c[2]
    )

    x, y, radius = map(
        int,
        (x, y, radius)
    )

    diameter_pixels = radius * 2

    # Egyptian 1-pound coin: 2.5 cm diameter
    real_diameter_cm = 2.5

    pixels_per_cm = (
        diameter_pixels / real_diameter_cm
    )

    print("Coin detected!")
    print("Center:", (x, y))
    print("Radius:", radius, "pixels")
    print("Diameter:", diameter_pixels, "pixels")
    print("Pixels per cm:", round(pixels_per_cm, 2))

    result = image.copy()

    cv2.circle(
        result,
        (x, y),
        radius,
        (0, 255, 0),
        3
    )

    cv2.circle(
        result,
        (x, y),
        5,
        (0, 0, 255),
        -1
    )

    output_path = Path("outputs/coin_detection.jpg")
    output_path.parent.mkdir(exist_ok=True)

    cv2.imwrite(
        str(output_path),
        result
    )

    print("Saved result:", output_path)


if __name__ == "__main__":
    detect_coin(IMAGE_PATH)
