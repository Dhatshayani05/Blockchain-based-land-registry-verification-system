import os
import cv2
import numpy as np


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "..", "dataset")

REAL_DIR = os.path.join(DATASET_DIR, "real_land_docs")
FORGED_DIR = os.path.join(DATASET_DIR, "forged_land_docs")

print("Base directory:", BASE_DIR)
print("Real path exists:", os.path.exists(REAL_DIR))
print("Forged path exists:", os.path.exists(FORGED_DIR))

IMG_SIZE = 224  # standard CNN input size

def load_images(folder, label):
    data = []
    labels = []

    for doc in os.listdir(folder):
        doc_path = os.path.join(folder, doc)

        if os.path.isdir(doc_path):
            for img_file in os.listdir(doc_path):
                img_path = os.path.join(doc_path, img_file)

                img = cv2.imread(img_path)
                if img is not None:
                    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
                    data.append(img)
                    labels.append(label)

    return np.array(data), np.array(labels)

real_data, real_labels = load_images(REAL_DIR, 0)     # 0 = REAL
forged_data, forged_labels = load_images(FORGED_DIR, 1)  # 1 = FORGED

X = np.concatenate((real_data, forged_data))
y = np.concatenate((real_labels, forged_labels))

X = X / 255.0  # normalize pixel values

print("Total images loaded:", len(X))
print("Label distribution:", np.unique(y, return_counts=True))
print("Preprocessing completed successfully.")
