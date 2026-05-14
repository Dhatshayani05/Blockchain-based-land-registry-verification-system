import pytesseract
from pdf2image import convert_from_path
import re

pytesseract.pytesseract.tesseract_cmd = "/opt/homebrew/bin/tesseract"


def extract_text_from_pdf(pdf_path, max_pages=2):
    try:
        images = convert_from_path(
            pdf_path,
            dpi=150,          # lower DPI = faster, still readable
            first_page=1,
            last_page=max_pages
        )
    except Exception as e:
        print(f"PDF conversion failed: {e}")
        return ""

    full_text = ""
    for img in images:
        try:
            text = pytesseract.image_to_string(img, lang="tam+eng")
            full_text += "\n" + text
        except Exception as e:
            print(f"OCR failed on page: {e}")
            continue

    return full_text.lower()


# ---------------- SMART PARAMETER EXTRACTION ----------------
def extract_land_parameters(text):

    params = {}
    text = text.lower()

    # --------------------------------------------------
    # 1. SURVEY NUMBER
    # --------------------------------------------------
    survey_patterns = [
        r"\b\d{1,4}\s*/\s*\d{1,4}[a-z]?\b",
        r"\b\d{1,4}\s*-\s*\d{1,4}\b",
        r"\b\d{1,4}[a-z]\b",
    ]

    for pattern in survey_patterns:
        match = re.search(pattern, text)
        if match:
            params["survey_number"] = match.group().replace(" ", "")
            break

    # --------------------------------------------------
    # 2. OWNER NAME
    # --------------------------------------------------
    lines = text.split("\n")

    owner_keywords = [
        "owner", "name", "s/o", "d/o", "w/o",
        "thiru", "tmt",
        "உரிமையாளர்", "பெயர்", "குமார", "மகன்", "மகள்"
    ]

    ignore_words = [
        "certified", "copy", "document", "register", "book",
        "volume", "page", "year", "stamp", "seal"
    ]

    for i, line in enumerate(lines):
        line_clean = line.strip()

        if any(k in line_clean for k in owner_keywords):
            candidates = [line_clean]
            if i + 1 < len(lines):
                candidates.append(lines[i+1].strip())
            if i + 2 < len(lines):
                candidates.append(lines[i+2].strip())

            for c in candidates:
                words = c.split()
                if 1 <= len(words) <= 5 and not any(w in c for w in ignore_words):
                    params["owner_name"] = c.title()
                    break

        if "owner_name" in params:
            break

    return params