import cv2
import numpy as np
from pdf2image import convert_from_path
import requests
import tempfile
import os

# CNN model (loaded once at startup)
_cnn_model = None

def _load_cnn():
    global _cnn_model
    if _cnn_model is not None:
        return _cnn_model
    model_path = os.path.join(os.path.dirname(__file__), "models", "mobilenet_forgery.h5")
    if os.path.exists(model_path):
        try:
            import tensorflow as tf
            _cnn_model = tf.keras.models.load_model(model_path)
            print(f"CNN model loaded from {model_path}")
        except Exception as e:
            print(f"CNN model load failed: {e}")
            _cnn_model = None
    return _cnn_model

# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────

# Minimum % of pixels that must differ to flag as forged
# Based on calibration: smallest real forgery changed 0.10%
# We use 0.08% to give safe margin
PIXEL_DIFF_THRESHOLD = 0.08   # percent (0.08 = 0.08%)

# IPFS gateway for fetching originals in production
IPFS_GATEWAY = "https://ipfs.io/ipfs/"


# ─────────────────────────────────────────────
#  PDF / IMAGE → PAGES
# ─────────────────────────────────────────────
def pdf_to_images(path):
    ext = os.path.splitext(path)[1].lower()

    if ext == ".pdf":
        pages = convert_from_path(path, dpi=300)
        return [cv2.cvtColor(np.array(p), cv2.COLOR_RGB2BGR) for p in pages]

    elif ext in [".png", ".jpg", ".jpeg"]:
        img = cv2.imread(path)
        if img is None:
            raise FileNotFoundError(f"Cannot load image: {path}")
        return [img]

    else:
        raise ValueError(f"Unsupported file type: {ext}")


# ─────────────────────────────────────────────
#  PIXEL DIFF COMPARISON
# ─────────────────────────────────────────────
def compare_pages(real_img, uploaded_img):
    # Resize uploaded to match real dimensions
    uploaded_resized = cv2.resize(
        uploaded_img,
        (real_img.shape[1], real_img.shape[0])
    )

    diff = cv2.absdiff(real_img, uploaded_resized)
    diff_gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)

    total_pixels = diff_gray.shape[0] * diff_gray.shape[1]
    nonzero_pixels = np.count_nonzero(diff_gray)
    changed_percent = (nonzero_pixels / total_pixels) * 100

    is_forged = changed_percent > PIXEL_DIFF_THRESHOLD

    return is_forged, round(changed_percent, 4), diff_gray


# ─────────────────────────────────────────────
#  FETCH ORIGINAL FROM IPFS  (production use)
# ─────────────────────────────────────────────
def fetch_original_from_ipfs(cid):
    try:
        url = f"{IPFS_GATEWAY}{cid}"
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        # Save to temp file and convert to images
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(response.content)
            tmp_path = tmp.name

        pages = pdf_to_images(tmp_path)
        os.unlink(tmp_path)
        return pages

    except Exception as e:
        raise Exception(f"Failed to fetch original from IPFS: {str(e)}")


# ─────────────────────────────────────────────
#  MAIN VERIFY FUNCTION  (called from app.py)
# ─────────────────────────────────────────────
def verify_document(pdf_paths, original_cid=None, original_pages=None):

    # --- Load uploaded pages ---
    uploaded_pages = []
    for pdf_path in pdf_paths:
        uploaded_pages.extend(pdf_to_images(pdf_path))

    if not uploaded_pages:
        return {
            "status": "ERROR",
            "reason": "Could not extract pages from uploaded document"
        }

    # --- MODE 1: Compare against IPFS original (production) ---
    if original_cid:
        try:
            original_pages = fetch_original_from_ipfs(original_cid)
        except Exception as e:
            return {
                "status": "ERROR",
                "reason": str(e)
            }

    # --- MODE 2: Compare against provided original pages (testing / post-registration) ---
    if original_pages:
        return _compare_against_original(uploaded_pages, original_pages)

    # --- MODE 3: Standalone — no original available ---
    # This happens when document is not yet registered.
    # We can only do basic structural checks here.
    return _standalone_check(uploaded_pages)


# ─────────────────────────────────────────────
#  COMPARISON MODE  (has original to compare)
# ─────────────────────────────────────────────
def _compare_against_original(uploaded_pages, original_pages):
    page_results = []
    forged_pages = []

    for i, (orig, uploaded) in enumerate(zip(original_pages, uploaded_pages)):
        is_forged, changed_pct, _ = compare_pages(orig, uploaded)

        result = {
            "page": i + 1,
            "forged": bool(is_forged),
            "changed_percent": float(changed_pct),
            "threshold": PIXEL_DIFF_THRESHOLD,
            "reason": f"Page {i+1} changed {changed_pct}% of pixels" if is_forged else "Clean"
        }
        page_results.append(result)

        if is_forged:
            forged_pages.append(i + 1)
            # Early stop — no need to check remaining pages
            break

    if forged_pages:
        return {
            "status": "FORGED",
            "reason": f"Tampering detected on page(s): {forged_pages}",
            "page_analysis": page_results
        }

    return {
        "status": "REAL",
        "page_analysis": page_results
    }


# ─────────────────────────────────────────────
#  CNN PREDICTION  (single page)
# ─────────────────────────────────────────────
def _cnn_predict_page(img):
    model = _load_cnn()
    if model is None:
        return None, None

    resized = cv2.resize(img, (224, 224))
    rgb     = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    arr     = rgb.astype("float32") / 255.0
    arr     = np.expand_dims(arr, axis=0)

    prob       = float(model.predict(arr, verbose=0)[0][0])
    is_forged  = prob > 0.5
    confidence = prob if is_forged else 1 - prob

    return bool(is_forged), round(confidence, 4)


# ─────────────────────────────────────────────
#  STANDALONE MODE  (no original to compare)
# ─────────────────────────────────────────────
def _standalone_check(uploaded_pages):
    page_results = []
    forged_pages = []
    cnn_available = _load_cnn() is not None

    for i, page_img in enumerate(uploaded_pages):
        gray = cv2.cvtColor(page_img, cv2.COLOR_BGR2GRAY)

        # Skip nearly blank pages (>95% white)
        white_ratio = float(np.sum(gray > 240)) / gray.size
        if white_ratio > 0.95:
            page_results.append({
                "page": i + 1,
                "forged": False,
                "reason": "Blank/near-blank page — skipped",
                "mode": "skipped"
            })
            continue

        # --- Try CNN first ---
        if cnn_available:
            is_forged, confidence = _cnn_predict_page(page_img)
            result = {
                "page": i + 1,
                "forged": bool(is_forged),
                "confidence": confidence,
                "reason": f"CNN detected forgery (confidence={confidence})" if is_forged else f"CNN: clean (confidence={confidence})",
                "mode": "CNN"
            }
            page_results.append(result)
            if is_forged:
                forged_pages.append(i + 1)

        # --- Fallback: block variance ---
        else:
            h, w = gray.shape
            block_size = 32
            variances = []
            for y in range(0, h - block_size, block_size):
                for x in range(0, w - block_size, block_size):
                    block = gray[y:y+block_size, x:x+block_size]
                    variances.append(float(np.var(block)))

            if not variances:
                continue

            variances  = np.array(variances)
            mean_var   = np.mean(variances)
            suspicious = np.sum(variances < mean_var * 0.01)
            ratio      = float(suspicious / len(variances))
            is_suspicious = ratio > 0.85

            result = {
                "page": i + 1,
                "forged": bool(is_suspicious),
                "suspicious_block_ratio": round(ratio, 4),
                "reason": f"Possible erase/whitewash (ratio={round(ratio,4)})" if is_suspicious else "No obvious tampering",
                "mode": "block_variance"
            }
            page_results.append(result)
            if is_suspicious:
                forged_pages.append(i + 1)

    mode = "CNN (MobileNetV2)" if cnn_available else "Block Variance Fallback"

    if forged_pages:
        return {
            "status": "FORGED",
            "reason": f"Tampering detected on page(s): {forged_pages}",
            "page_analysis": page_results
        }

    return {
        "status": "REAL",
        "confidence": 0.85 if cnn_available else 0.60,
        "note": "No original available — standalone analysis",
        "page_analysis": page_results
    }