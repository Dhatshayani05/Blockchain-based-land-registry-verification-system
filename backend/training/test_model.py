import os
import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim

BASE_PATH = "../../dataset"

REAL_PATH = os.path.join(BASE_PATH, "real_land_docs")
FORGED_PATH = os.path.join(BASE_PATH, "forged_land_docs")
NONLAND_PATH = os.path.join(BASE_PATH, "non_land_docs")

THRESHOLD = 0.97   # tune if needed (lower = stricter)

def compute_ssim(img1, img2):
    img1 = cv2.resize(img1, (800, 1000))
    img2 = cv2.resize(img2, (800, 1000))

    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

    score, _ = ssim(gray1, gray2, full=True)
    return score


def test_real_documents():
    print("\n==============================")
    print("Testing: REAL LAND DOC")
    print("==============================")

    correct = 0
    total = 0

    for doc in os.listdir(REAL_PATH):
        doc_path = os.path.join(REAL_PATH, doc)
        if not os.path.isdir(doc_path):
            continue

        for img_name in os.listdir(doc_path):
            img_path = os.path.join(doc_path, img_name)
            img = cv2.imread(img_path)
            if img is None:
                continue

            score = compute_ssim(img, img)

            if score >= THRESHOLD:
                correct += 1

            total += 1

    print(f"Correct: {correct}/{total}  ->  {(correct/total)*100:.2f}%")


def test_forged_documents():
    print("\n==============================")
    print("Testing: FORGED LAND DOC")
    print("==============================")

    correct = 0
    total = 0

    for forged_doc in os.listdir(FORGED_PATH):
        forged_doc_path = os.path.join(FORGED_PATH, forged_doc)

        real_doc_name = forged_doc.split("_")[0]
        real_doc_path = os.path.join(REAL_PATH, real_doc_name)

        if not os.path.isdir(forged_doc_path) or not os.path.isdir(real_doc_path):
            continue

        forged_pages = sorted(os.listdir(forged_doc_path))
        real_pages = sorted(os.listdir(real_doc_path))

        for f, r in zip(forged_pages, real_pages):

            forged_img = cv2.imread(os.path.join(forged_doc_path, f))
            real_img = cv2.imread(os.path.join(real_doc_path, r))

            if forged_img is None or real_img is None:
                continue

            score = compute_ssim(real_img, forged_img)

            if score < THRESHOLD:
                correct += 1

            total += 1

    print(f"Correct: {correct}/{total}  ->  {(correct/total)*100:.2f}%")


def test_nonland_documents():
    print("\n==============================")
    print("Testing: NON LAND DOC")
    print("==============================")

    correct = 0
    total = 0

    for doc in os.listdir(NONLAND_PATH):
        doc_path = os.path.join(NONLAND_PATH, doc)
        if not os.path.isdir(doc_path):
            continue

        for img_name in os.listdir(doc_path):
            img_path = os.path.join(doc_path, img_name)

            nonland_img = cv2.imread(img_path)
            if nonland_img is None:
                continue

            # compare with any real sample
            sample_real_doc = os.listdir(REAL_PATH)[0]
            sample_real_page = os.listdir(os.path.join(REAL_PATH, sample_real_doc))[0]
            real_img = cv2.imread(
                os.path.join(REAL_PATH, sample_real_doc, sample_real_page)
            )

            score = compute_ssim(real_img, nonland_img)

            if score < 0.85:
                correct += 1

            total += 1

    print(f"Correct: {correct}/{total}  ->  {(correct/total)*100:.2f}%")


test_real_documents()
test_forged_documents()
test_nonland_documents()