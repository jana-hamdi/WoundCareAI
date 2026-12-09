
import os
from dotenv import load_dotenv
from inference_sdk import InferenceHTTPClient, InferenceConfiguration

load_dotenv()

client = InferenceHTTPClient(
    api_url="https://serverless.roboflow.com",
    api_key=os.getenv("ROBOFLOW_API_KEY")
).configure(
    InferenceConfiguration(api_key_transport="header")
)

IMAGE_PATH = "data/sample_coin.jpg"
MODEL_ID = "coin-vwpuw/2"

print("Sending image to Roboflow...")

result = client.infer(
    IMAGE_PATH,
    model_id=MODEL_ID
)

print("\n=== ROBOFLOW COIN DETECTION ===")

predictions = result.get("predictions", [])

if not predictions:
    print("No coin detected.")
else:
    for prediction in predictions:
        print("Class:", prediction["class"])
        print("Confidence:", round(prediction["confidence"], 3))
        print("Center X:", prediction["x"])
        print("Center Y:", prediction["y"])
        print("Width:", prediction["width"])
        print("Height:", prediction["height"])

print("\nDetection test completed!")
