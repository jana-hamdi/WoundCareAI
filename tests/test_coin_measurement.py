
from src.coin_measurement import measure_coin

image_path = "data/sample_coin.jpg"

prediction = {
    "x": 209,
    "y": 303.5,
    "width": 246,
    "height": 193,
    "confidence": 0.855,
    "class": "1 pound"
}

result = measure_coin(image_path, prediction)

for key, value in result.items():
    print(key, ":", value)
