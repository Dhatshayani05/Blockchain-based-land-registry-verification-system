def normalize(text):
    if not text:
        return ""
    return text.strip().lower().replace(" ", "").replace(".", "").replace(",", "")


def collect_field_values(extracted_pages, field):
    values = []
    for page in extracted_pages:
        if field in page and page[field]:
            values.append(normalize(str(page[field])))
    return values


def check_consistency(values):
    """
    Returns True if all values same OR only one value exists
    """
    if len(values) <= 1:
        return True
    return len(set(values)) == 1


def detect_conflicts(values):
    """
    Returns True if multiple different values exist
    """
    return len(set(values)) > 1


def validate_document_logic(extracted_pages):
    """
    MAIN SEMANTIC VALIDATION ENGINE
    """

    report = {
        "owner_consistent": True,
        "survey_consistent": True,
        "patta_consistent": True,
        "sufficient_data": True,
        "reason": []
    }

    # ---------- Collect values ----------
    owner_values = collect_field_values(extracted_pages, "owner_name")
    survey_values = collect_field_values(extracted_pages, "survey_number")
    patta_values = collect_field_values(extracted_pages, "patta_number")

    total_detected_fields = len(owner_values) + len(survey_values) + len(patta_values)

    # ---------- Basic presence check ----------
    if total_detected_fields < 2:
        report["sufficient_data"] = False
        report["reason"].append("Not enough land parameters detected")

    # ---------- Owner check ----------
    if detect_conflicts(owner_values):
        report["owner_consistent"] = False
        report["reason"].append("Owner name mismatch across pages")

    # ---------- Survey check ----------
    if detect_conflicts(survey_values):
        report["survey_consistent"] = False
        report["reason"].append("Survey number mismatch across pages")

    # ---------- Patta check ----------
    if detect_conflicts(patta_values):
        report["patta_consistent"] = False
        report["reason"].append("Patta number mismatch across pages")

    # ---------- Final decision ----------
    is_valid = (
        report["owner_consistent"] and
        report["survey_consistent"] and
        report["patta_consistent"] and
        report["sufficient_data"]
    )

    return is_valid, report