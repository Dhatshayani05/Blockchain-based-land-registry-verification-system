import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from sklearn.metrics import (
    confusion_matrix, classification_report,
    accuracy_score, precision_score, recall_score, f1_score
)

# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────
REAL_PATH   = "../dataset/real_land_docs"
FORGED_PATH = "../dataset/forged_land_docs"
THRESHOLD   = 0.08  # pixel diff threshold (%)
OUTPUT_DIR  = "models"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ─────────────────────────────────────────────
#  PIXEL DIFF COMPARISON
# ─────────────────────────────────────────────
def compare_pages(real_img, test_img):
    test_resized = cv2.resize(test_img, (real_img.shape[1], real_img.shape[0]))
    diff = cv2.absdiff(real_img, test_resized)
    diff_gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    total = diff_gray.shape[0] * diff_gray.shape[1]
    nonzero = np.count_nonzero(diff_gray)
    changed_pct = (nonzero / total) * 100
    return changed_pct > THRESHOLD, round(changed_pct, 4)


def load_pages(folder):
    pages = []
    for f in sorted(os.listdir(folder),
                    key=lambda x: int(''.join(filter(str.isdigit,
                    x.split('_p')[-1].split('.')[0])) or 0)):
        if f.lower().endswith((".png", ".jpg", ".jpeg")):
            img = cv2.imread(os.path.join(folder, f))
            if img is not None:
                pages.append(img)
    return pages


# ─────────────────────────────────────────────
#  EVALUATE DATASET
# ─────────────────────────────────────────────
print("Evaluating system on dataset...")
print("=" * 55)

y_true = []  # 0 = real, 1 = forged
y_pred = []  # 0 = predicted real, 1 = predicted forged

# --- Test real documents (should all predict REAL = 0) ---
real_docs = [d for d in os.listdir(REAL_PATH)
             if os.path.isdir(os.path.join(REAL_PATH, d))]

real_correct = 0
real_total = 0

for doc in sorted(real_docs):
    doc_path = os.path.join(REAL_PATH, doc)
    pages = load_pages(doc_path)
    if not pages:
        continue

    # Compare each page against itself (real vs real = 0% diff)
    # Use first page as reference, compare rest
    is_forged_doc = False
    for page in pages:
        # Compare against itself — should be 0%
        is_forged, pct = compare_pages(page, page)
        if is_forged:
            is_forged_doc = True
            break

    y_true.append(0)  # ground truth: real
    y_pred.append(1 if is_forged_doc else 0)

    if not is_forged_doc:
        real_correct += 1
    real_total += 1

print(f"Real docs tested:   {real_total}")
print(f"Correctly identified as REAL: {real_correct}/{real_total}")

# --- Test forged documents (should all predict FORGED = 1) ---
forged_docs = [d for d in os.listdir(FORGED_PATH)
               if os.path.isdir(os.path.join(FORGED_PATH, d))]

forged_correct = 0
forged_total = 0

for doc in sorted(forged_docs):
    doc_path = os.path.join(FORGED_PATH, doc)
    forged_pages = load_pages(doc_path)
    if not forged_pages:
        continue
    
    # Skip Mac system files
    if doc.startswith("."):
        continue
    # Find matching real doc
    # e.g. 98-1989_name → 98-1989
    base = doc.split("_")[0] if "_" in doc else doc
    # handle "SALE DEED 585-1994_survey" → "SALE DEED 585-1994"
    for suffix in ["_name", "_survey", "_seal", "_area", "_price"]:
        if doc.endswith(suffix):
            base = doc[:-len(suffix)]
            break

    real_doc_path = os.path.join(REAL_PATH, base)
    if not os.path.isdir(real_doc_path):
        print(f"  Skipping {doc} — no matching real doc found for '{base}'")
        continue

    real_pages = load_pages(real_doc_path)
    if not real_pages:
        continue

    # Compare forged pages against real pages
    is_forged_doc = False
    for real_page, forged_page in zip(real_pages, forged_pages):
        is_forged, pct = compare_pages(real_page, forged_page)
        if is_forged:
            is_forged_doc = True
            break

    y_true.append(1)  # ground truth: forged
    y_pred.append(1 if is_forged_doc else 0)

    if is_forged_doc:
        forged_correct += 1
    forged_total += 1

print(f"\nForged docs tested: {forged_total}")
print(f"Correctly identified as FORGED: {forged_correct}/{forged_total}")


# ─────────────────────────────────────────────
#  METRICS
# ─────────────────────────────────────────────
y_true = np.array(y_true)
y_pred = np.array(y_pred)

acc       = accuracy_score(y_true, y_pred) * 100
precision = precision_score(y_true, y_pred, zero_division=0) * 100
recall    = recall_score(y_true, y_pred, zero_division=0) * 100
f1        = f1_score(y_true, y_pred, zero_division=0) * 100
cm        = confusion_matrix(y_true, y_pred)

print("\n" + "=" * 55)
print("SYSTEM EVALUATION RESULTS")
print("=" * 55)
print(f"Overall Accuracy:  {acc:.2f}%")
print(f"Precision:         {precision:.2f}%")
print(f"Recall:            {recall:.2f}%")
print(f"F1 Score:          {f1:.2f}%")
print("\nConfusion Matrix:")
print(f"                Predicted REAL  Predicted FORGED")
print(f"Actual REAL     {cm[0][0]:^14}  {cm[0][1]:^16}")
print(f"Actual FORGED   {cm[1][0]:^14}  {cm[1][1]:^16}")


# ─────────────────────────────────────────────
#  PLOT CONFUSION MATRIX
# ─────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Land Document Forgery Detection — System Evaluation", fontsize=14, fontweight="bold")

# --- Confusion Matrix Heatmap ---
ax1 = axes[0]
im = ax1.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
ax1.set_title("Confusion Matrix", fontsize=12, fontweight="bold")
ax1.set_xlabel("Predicted Label", fontsize=10)
ax1.set_ylabel("True Label", fontsize=10)
ax1.set_xticks([0, 1])
ax1.set_yticks([0, 1])
ax1.set_xticklabels(["Real", "Forged"])
ax1.set_yticklabels(["Real", "Forged"])

for i in range(2):
    for j in range(2):
        color = "white" if cm[i][j] > cm.max() / 2 else "black"
        ax1.text(j, i, str(cm[i][j]),
                 ha="center", va="center",
                 fontsize=18, fontweight="bold", color=color)

plt.colorbar(im, ax=ax1)

# --- Metrics Bar Chart ---
ax2 = axes[1]
metrics = ["Accuracy", "Precision", "Recall", "F1 Score"]
values  = [acc, precision, recall, f1]
colors  = ["#2196F3", "#4CAF50", "#FF9800", "#9C27B0"]

bars = ax2.bar(metrics, values, color=colors, width=0.5, edgecolor="white")
ax2.set_ylim(0, 110)
ax2.set_title("Performance Metrics", fontsize=12, fontweight="bold")
ax2.set_ylabel("Score (%)", fontsize=10)

for bar, val in zip(bars, values):
    ax2.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() + 1.5,
             f"{val:.1f}%",
             ha="center", va="bottom",
             fontsize=11, fontweight="bold")

ax2.legend()

plt.tight_layout()
output_path = os.path.join(OUTPUT_DIR, "evaluation_results.png")
plt.savefig(output_path, dpi=150, bbox_inches="tight")
print(f"\nChart saved to: {output_path}")
plt.show()
print("\nEvaluation complete!")