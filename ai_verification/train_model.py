import os
import cv2
import numpy as np
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense
from tensorflow.keras.optimizers import Adam
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "..", "dataset")

REAL_DIR = os.path.join(DATASET_DIR, "real_land_docs")
FORGED_DIR = os.path.join(DATASET_DIR, "forged_land_docs")

IMG_SIZE = 224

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

real_data, real_labels = load_images(REAL_DIR, 0)
forged_data, forged_labels = load_images(FORGED_DIR, 1)

X = np.concatenate((real_data, forged_data)) / 255.0
y = np.concatenate((real_labels, forged_labels))

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = Sequential([
    Conv2D(32, (3,3), activation='relu', input_shape=(IMG_SIZE, IMG_SIZE, 3)),
    MaxPooling2D(2,2),

    Conv2D(64, (3,3), activation='relu'),
    MaxPooling2D(2,2),

    Flatten(),
    Dense(128, activation='relu'),
    Dense(1, activation='sigmoid')
])

model.compile(
    optimizer=Adam(learning_rate=0.0001),
    loss='binary_crossentropy',
    metrics=['accuracy']
)

history = model.fit(
    X_train, y_train,
    epochs=10,
    validation_data=(X_test, y_test),
    batch_size=4
)

loss, accuracy = model.evaluate(X_test, y_test)
print("Test Accuracy:", accuracy)

model.save("forgery_detection_model.h5")
print("Model saved as forgery_detection_model.h5")
