import cv2
import numpy as np
import os
from tensorflow.keras.models import load_model

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.join(BASE_DIR, "..")

MODEL_PATH = os.path.join(PROJECT_DIR, "forgery_detection_model.h5")
DATASET_DIR = os.path.join(PROJECT_DIR, "dataset")

TEST_IMAGE_PATH = os.path.join(
    DATASET_DIR,
    "forged_land_docs",
    "760-1990_forged",
    "page_1.png"
)

print("Model path exists:", os.path.exists(MODEL_PATH))
print("Test image exists:", os.path.exists(TEST_IMAGE_PATH))

model = load_model(MODEL_PATH)
IMG_SIZE = 224

def predict_image(image_path):
    img = cv2.imread(image_path)

    if img is None:
        print("Error: Image not found at", image_path)
        return

    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
    img = img / 255.0
    img = np.expand_dims(img, axis=0)

    prediction = model.predict(img)[0][0]

    if prediction > 0.5:
        result = "FORGED"
    else:
        result = "REAL"

    print("Prediction score:", prediction)
    print("Result:", result)

if __name__ == "__main__":
    predict_image(TEST_IMAGE_PATH)
