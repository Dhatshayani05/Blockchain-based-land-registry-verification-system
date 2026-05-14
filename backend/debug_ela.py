"""
Run this from your project root:
    python debug_ela.py

It will print ELA scores and block variance scores for every page
of a real doc and a forged doc so we can set the right thresholds.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

import cv2
import numpy as np
from pdf2image import convert_from_path
from PIL import Image
import io

# ── CONFIG ──────────────────────────────────────────────
# Change these two paths to one real and one forged PDF from your dataset
REAL_PDF   = "../dataset/real_land_docs/98-1989/98-1989_p2.png"   # or .pdf
FORGED_PDF = "../dataset/forged_land_docs/98-1989_name/98-1989_p2.png"

ELA_QUALITIES = [70, 80, 90, 95]   # we test multiple qualities
# ────────────────────────────────────────────────────────


def load_image(path):
    """Load PNG or PDF page as numpy BGR array."""
    if path.lower().endswith(".pdf"):
        pages = convert_from_path(path, dpi=300)
        return cv2.cvtColor(np.array(pages[0]), cv2.COLOR_RGB2BGR)
    else:
        img = cv2.imread(path)
        if img is None:
            raise FileNotFoundError(f"Cannot load: {path}")
        return img


def ela_score(img, quality):
    pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert("RGB")
    buf = io.BytesIO()
    pil_img.save(buf, format="JPEG", quality=quality)
    buf.seek(0)
    compressed = Image.open(buf).convert("RGB")

    diff = np.abs(
        np.array(pil_img, dtype=np.float32) -
        np.array(compressed, dtype=np.float32)
    ) * 15
    diff = np.clip(diff, 0, 255).astype(np.uint8)
    gray = cv2.cvtColor(diff, cv2.COLOR_RGB2GRAY)
    return round(float(np.mean(gray)), 3)


def block_variance_score(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    block_size = 32
    variances = []
    for y in range(0, h - block_size, block_size):
        for x in range(0, w - block_size, block_size):
            variances.append(float(np.var(gray[y:y+block_size, x:x+block_size])))
    if not variances:
        return 0.0
    variances = np.array(variances)
    mean_var = np.mean(variances)
    suspicious = np.sum(variances < mean_var * 0.05)
    return round(suspicious / len(variances), 4)


def analyse(label, path):
    print(f"\n{'='*55}")
    print(f"  {label}")
    print(f"  File: {path}")
    print(f"{'='*55}")

    try:
        img = load_image(path)
    except FileNotFoundError as e:
        print(f"  ERROR: {e}")
        return

    print(f"  Image size: {img.shape[1]}x{img.shape[0]} px")

    print(f"\n  ELA scores at different qualities:")
    for q in ELA_QUALITIES:
        score = ela_score(img, q)
        flag = "⚠️  SUSPICIOUS" if score > 25 else "✅ clean"
        print(f"    quality={q}  →  ela_mean={score:>8.3f}   {flag}")

    bv = block_variance_score(img)
    flag = "⚠️  SUSPICIOUS" if bv > 0.08 else "✅ clean"
    print(f"\n  Block variance suspicious ratio: {bv}   {flag}")


if __name__ == "__main__":
    analyse("REAL DOCUMENT", REAL_PDF)
    analyse("FORGED DOCUMENT", FORGED_PDF)

    print(f"\n{'='*55}")
    print("  ACTION: Look at the ELA scores above.")
    print("  The right threshold sits BETWEEN real and forged scores.")
    print(f"{'='*55}\n")