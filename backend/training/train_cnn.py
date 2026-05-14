import os
import cv2
import numpy as np
import random
import tensorflow as tf

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout, Input
from tensorflow.keras.utils import to_categorical, Sequence
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

# -------- MEMORY SAFETY --------
tf.config.set_visible_devices([], 'GPU')
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

IMG_SIZE = 224
PATCH = 112
BATCH_SIZE = 4
EPOCHS = 15

BASE_PATH = "../../dataset"
REAL_PATH = os.path.join(BASE_PATH, "real_land_docs")
FORGED_PATH = os.path.join(BASE_PATH, "forged_land_docs")
NONLAND_PATH = os.path.join(BASE_PATH, "non_land_docs")

# ---------- SAFE PATCH ----------
def safe_patch(img):
    if img is None:
        return None

    h, w = img.shape[:2]
    if h < PATCH or w < PATCH:
        return None

    y = random.randint(0, h-PATCH)
    x = random.randint(0, w-PATCH)

    patch = img[y:y+PATCH, x:x+PATCH]
    if patch is None or patch.size == 0:
        return None

    patch = cv2.resize(patch, (IMG_SIZE, IMG_SIZE))
    return patch.astype("float32") / 255.0


# ---------- FORGERY MASK ----------
def get_forgery_mask(real_img, forged_img):
    try:
        forged_img = cv2.resize(forged_img, (real_img.shape[1], real_img.shape[0]))
        g1 = cv2.cvtColor(real_img, cv2.COLOR_BGR2GRAY)
        g2 = cv2.cvtColor(forged_img, cv2.COLOR_BGR2GRAY)
        diff = cv2.absdiff(g1, g2)
        _, mask = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
        kernel = np.ones((5,5),np.uint8)
        return cv2.dilate(mask,kernel,iterations=2)
    except:
        return None


# ---------- GENERATOR ----------
class SmartGenerator(Sequence):

    def __init__(self, batch_size=BATCH_SIZE):
        super().__init__()
        self.batch_size = batch_size

        print("Preparing dataset paths...")
        self.real_pages = self.collect_pages(REAL_PATH)
        self.forged_pages = self.collect_pages(FORGED_PATH)
        self.nonland_pages = self.collect_pages(NONLAND_PATH)

        print(f"REAL:{len(self.real_pages)}  FORGED:{len(self.forged_pages)}  NONLAND:{len(self.nonland_pages)}")

    def collect_pages(self, folder):
        pages=[]
        for doc in os.listdir(folder):
            docp=os.path.join(folder,doc)
            if not os.path.isdir(docp):
                continue
            for img in os.listdir(docp):
                if img.lower().endswith((".png",".jpg",".jpeg")):
                    pages.append(os.path.join(docp,img))
        return pages

    def __len__(self):
        return 150

    def __getitem__(self,idx):

        X=[]
        y=[]

        while len(X)<self.batch_size:

            choice=random.choice([0,1,2])

            # -------- REAL --------
            if choice==0:
                img=cv2.imread(random.choice(self.real_pages))
                patch=safe_patch(img)
                if patch is not None:
                    X.append(patch)
                    y.append(0)

            # -------- NONLAND --------
            elif choice==2:
                img=cv2.imread(random.choice(self.nonland_pages))
                patch=safe_patch(img)
                if patch is not None:
                    X.append(patch)
                    y.append(2)

            # -------- FORGED --------
            else:
                fpath=random.choice(self.forged_pages)
                forged=cv2.imread(fpath)
                if forged is None:
                    continue

                folder=os.path.basename(os.path.dirname(fpath))
                base=folder.split("_")[0]
                real_page=os.path.join(REAL_PATH,base,os.path.basename(fpath))

                if not os.path.exists(real_page):
                    patch=safe_patch(forged)
                    if patch is not None:
                        X.append(patch)
                        y.append(0)
                    continue

                real=cv2.imread(real_page)
                if real is None:
                    continue

                mask=get_forgery_mask(real,forged)
                if mask is None:
                    continue

                found=False
                h,w=mask.shape

                for _ in range(6):
                    if h < PATCH or w < PATCH:
                        break

                    y0=random.randint(0,h-PATCH)
                    x0=random.randint(0,w-PATCH)

                    if np.mean(mask[y0:y0+PATCH,x0:x0+PATCH])>12:
                        patch=forged[y0:y0+PATCH,x0:x0+PATCH]
                        if patch.size>0:
                            patch=cv2.resize(patch,(IMG_SIZE,IMG_SIZE))
                            X.append(patch.astype("float32")/255.0)
                            y.append(1)
                            found=True
                            break

                if not found:
                    patch=safe_patch(forged)
                    if patch is not None:
                        X.append(patch)
                        y.append(0)

        return np.array(X,dtype="float32"), to_categorical(np.array(y),3)


# ---------- MODEL ----------
model = Sequential([
    Input(shape=(224,224,3)),
    Conv2D(32,3,activation='relu'), MaxPooling2D(),
    Conv2D(64,3,activation='relu'), MaxPooling2D(),
    Conv2D(128,3,activation='relu'), MaxPooling2D(),
    Conv2D(256,3,activation='relu'), MaxPooling2D(),
    Flatten(),
    Dense(256,activation='relu'),
    Dropout(0.5),
    Dense(3,activation='softmax')
])

model.compile(optimizer='adam',loss='categorical_crossentropy',metrics=['accuracy'])

early=EarlyStopping(monitor='loss',patience=4,restore_best_weights=True)
lr=ReduceLROnPlateau(monitor='loss',factor=0.3,patience=2,min_lr=1e-5)

print("Starting SAFE training...")
train_gen=SmartGenerator()

model.fit(train_gen,epochs=EPOCHS,callbacks=[early,lr],verbose=1)

print("Saving model...")
model.save("../models/land_forgery_cnn.h5")
print("Training Completed Successfully!")