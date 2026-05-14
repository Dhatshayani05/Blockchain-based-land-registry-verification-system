import os
import cv2
import numpy as np
import tensorflow as tf

from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
from tensorflow.keras.preprocessing.image import ImageDataGenerator

from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight


# ---------------------------------------------------
# CONFIG
# ---------------------------------------------------

IMG_SIZE = 224
BATCH_SIZE = 8
EPOCHS = 30
LEARNING_RATE = 1e-4

BASE_PATH = "../../dataset"
REAL_PATH = os.path.join(BASE_PATH, "real_land_docs")
FORGED_PATH = os.path.join(BASE_PATH, "forged_land_docs")

MODEL_PATH = "../backend/models/mobilenet_forgery.h5"

tf.config.set_visible_devices([], "GPU")
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"


# ---------------------------------------------------
# LOAD IMAGES
# ---------------------------------------------------

def load_images_from_folder(folder, label):

    images = []
    labels = []

    for doc in sorted(os.listdir(folder)):

        doc_path = os.path.join(folder, doc)

        if not os.path.isdir(doc_path):
            continue

        for img_name in sorted(os.listdir(doc_path)):

            if not img_name.lower().endswith((".png", ".jpg", ".jpeg")):
                continue

            img_path = os.path.join(doc_path, img_name)

            img = cv2.imread(img_path)

            if img is None:
                continue

            img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = img.astype("float32") / 255.0

            images.append(img)
            labels.append(label)

    return images, labels


# ---------------------------------------------------
# BUILD DATASET
# ---------------------------------------------------

print("Loading real documents...")
real_images, real_labels = load_images_from_folder(REAL_PATH, 0)

print("Loading forged documents...")
forged_images, forged_labels = load_images_from_folder(FORGED_PATH, 1)

X = np.array(real_images + forged_images, dtype="float32")
y = np.array(real_labels + forged_labels, dtype="int32")

print("Total dataset:", len(X))

# shuffle
idx = np.random.permutation(len(X))
X, y = X[idx], y[idx]

# train / validation split
X_train, X_val, y_train, y_val = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Train:", len(X_train), "Validation:", len(X_val))


# ---------------------------------------------------
# CLASS WEIGHTS
# ---------------------------------------------------

class_weights = compute_class_weight(
    class_weight="balanced",
    classes=np.unique(y_train),
    y=y_train
)

class_weight_dict = dict(enumerate(class_weights))


# ---------------------------------------------------
# DATA AUGMENTATION
# ---------------------------------------------------

datagen = ImageDataGenerator(
    rotation_range=5,
    width_shift_range=0.05,
    height_shift_range=0.05,
    brightness_range=[0.8, 1.2],
    zoom_range=0.05,
    horizontal_flip=False,
    vertical_flip=False
)

datagen.fit(X_train)


# ---------------------------------------------------
# BUILD MODEL — MobileNetV2 + CUSTOM LAYERS
# ---------------------------------------------------

print("\nBuilding MobileNetV2 model...")

# Load pretrained MobileNetV2
base_model = MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights="imagenet"
)

for layer in base_model.layers[:100]:
    layer.trainable = False

# ------------------------------
# Fine-tune TOP layers
# ------------------------------

for layer in base_model.layers[100:]:
    layer.trainable = True


# ------------------------------
# CUSTOM CLASSIFICATION HEAD
# ------------------------------

x = base_model.output

x = GlobalAveragePooling2D()(x)

x = Dense(256, activation="relu")(x)
x = Dropout(0.5)(x)

x = Dense(128, activation="relu")(x)
x = Dropout(0.3)(x)

output = Dense(1, activation="sigmoid")(x)

model = Model(inputs=base_model.input, outputs=output)

model.compile(
    optimizer=Adam(learning_rate=LEARNING_RATE),
    loss="binary_crossentropy",
    metrics=["accuracy", tf.keras.metrics.AUC(name="auc")]
)

print("\nModel summary:")
model.summary()

print("Total layers:", len(model.layers))
print("Trainable layers:", sum(1 for l in model.layers if l.trainable))


# ---------------------------------------------------
# CALLBACKS
# ---------------------------------------------------

callbacks = [

    EarlyStopping(
        monitor="val_auc",
        patience=5,
        restore_best_weights=True,
        mode="max"
    ),

    ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.3,
        patience=3,
        min_lr=1e-6
    ),

    ModelCheckpoint(
        filepath=MODEL_PATH,
        monitor="val_auc",
        save_best_only=True,
        mode="max"
    )

]


# ---------------------------------------------------
# TRAIN
# ---------------------------------------------------

print("\nTraining model...")

history = model.fit(

    datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),

    steps_per_epoch=len(X_train) // BATCH_SIZE,

    epochs=EPOCHS,

    validation_data=(X_val, y_val),

    class_weight=class_weight_dict,

    callbacks=callbacks

)


# ---------------------------------------------------
# EVALUATE
# ---------------------------------------------------

print("\nEvaluating model...")

results = model.evaluate(X_val, y_val, verbose=0)

print("Validation Loss:", results[0])
print("Validation Accuracy:", results[1] * 100)
print("Validation AUC:", results[2])


print("\nModel saved to:", MODEL_PATH)
print("Training complete.")