from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import cv2
import re

from ipfs_service import upload_to_ipfs
from ai_service import verify_document
from ocr_service import extract_text_from_pdf, extract_land_parameters
from blockchain_service import generate_hash, store_document_on_blockchain, verify_document_on_blockchain, contract, to_bytes32

UPLOAD_FOLDER = "../uploads/temp_docs"

# Path to your local dataset of original real documents
REAL_DOCS_PATH = "../dataset/real_land_docs"

app = Flask(__name__)
CORS(app)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------------- CLEANUP HELPER ----------------
def cleanup_files(paths):
    for path in paths:
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            pass


# ---------------- REGISTER ROUTE ----------------
@app.route("/verify-and-register", methods=["POST"])
def verify_and_register():

    files = request.files.getlist("documents")

    if not files:
        return jsonify({"error": "No files uploaded"}), 400

    saved_paths = []

    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            return jsonify({"error": "Only PDF files allowed"}), 400

        path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(path)
        saved_paths.append(path)

    try:
        # ---------- STEP 1 : HASH + BLOCKCHAIN DUPLICATE CHECK ----------
        # Always use first file as the primary document hash
        doc_hash = generate_hash(saved_paths[0])

        exists = verify_document_on_blockchain(doc_hash)

        if exists:
            # Fetch CID from blockchain to show IPFS link
            try:
                cid, uploader, timestamp = contract.functions.getDocument(to_bytes32(doc_hash)).call()
                ipfs_url = f"http://127.0.0.1:9090/ipfs/{cid}" if cid else None
            except Exception:
                cid = None
                ipfs_url = None

            return jsonify({
                "status": "ALREADY REGISTERED",
                "message": "This document is already present in government registry",
                "hash": doc_hash,
                "ipfs_cid": cid,
                "ipfs_url": ipfs_url
            }), 200

        # ---------- STEP 2 : LOAD ORIGINAL PAGES FOR PIXEL DIFF ----------
        uploaded_filename = os.path.splitext(os.path.basename(saved_paths[0]))[0]
        base_doc_name = re.split(r"_(name|survey|seal|area|price)", uploaded_filename)[0]
        original_folder = os.path.join(REAL_DOCS_PATH, base_doc_name)

        original_pages = None
        if os.path.isdir(original_folder):
            page_files = sorted([
                f for f in os.listdir(original_folder)
                if f.lower().endswith((".png", ".jpg", ".jpeg"))
            ], key=lambda x: int(''.join(filter(str.isdigit, x.split('_p')[-1].split('.')[0])) or 0))
            original_pages = [
                cv2.imread(os.path.join(original_folder, f))
                for f in page_files
            ]
            original_pages = [p for p in original_pages if p is not None]

        # ---------- STEP 3 : OCR EXTRACTION (runs for all uploads) ----------
        text = extract_text_from_pdf(saved_paths[0])
        extracted_params = extract_land_parameters(text) if text else {}

        print("\n" + "="*50)
        print("OCR EXTRACTED TEXT:")
        print(text[:1000] if text else "No text extracted")
        print("\nEXTRACTED PARAMETERS:")
        print(extracted_params) 
        print("="*50 + "\n")

        # ---------- STEP 4 : AI VERIFICATION ----------
        ai_result = verify_document(saved_paths, original_pages=original_pages)

        if ai_result["status"] != "REAL":
            return jsonify({
                "status": "REJECTED",
                "reason": "AI detected tampering or forgery",
                "ai_result": ai_result
            }), 200

        # ---------- STEP 5 : UPLOAD TO IPFS ----------
        ipfs_data = upload_to_ipfs(saved_paths[0])

        # ---------- STEP 6 : STORE IN BLOCKCHAIN ----------
        store_document_on_blockchain(doc_hash, ipfs_data["cid"])

        return jsonify({
            "status": "REGISTERED",
            "hash": doc_hash,
            "ipfs_cid": ipfs_data["cid"],
            "ipfs_url": ipfs_data["url"],
            "ai_result": ai_result,
            "extracted_parameters": extracted_params
        }), 200

    except ConnectionError as e:
        return jsonify({
            "error": "Blockchain connection failed",
            "detail": str(e)
        }), 503

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "detail": str(e)
        }), 500

    finally:
        # Always clean up temp files regardless of outcome
        cleanup_files(saved_paths)


# ---------------- VERIFY ROUTE ----------------
@app.route("/verify-document", methods=["POST"])
def verify_document_route():

    files = request.files.getlist("documents")

    if not files:
        return jsonify({"error": "No files uploaded"}), 400

    file = files[0]

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files allowed"}), 400

    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    try:
        # STEP 1 — BLOCKCHAIN HASH CHECK (exact match = original)
        doc_hash = generate_hash(path)
        exists = verify_document_on_blockchain(doc_hash)

        if exists:
            return jsonify({
                "status": "AUTHENTIC ORIGINAL",
                "message": "Exact government registered document",
                "hash": doc_hash
            }), 200

        # STEP 2 — AI TAMPER CHECK
        # Try to get CID from blockchain so we can compare against original
        # If not registered, falls back to standalone structural check
        try:
            stored_cid = contract.functions.getCID(to_bytes32(doc_hash)).call()
        except Exception:
            stored_cid = None

        ai_result = verify_document([path], original_cid=stored_cid)

        if ai_result["status"] == "FORGED":
            return jsonify({
                "status": "TAMPERED DOCUMENT",
                "message": "Document was altered after registration",
                "ai_analysis": ai_result
            }), 200

        # STEP 3 — CLEAN BUT NOT REGISTERED
        return jsonify({
            "status": "NOT REGISTERED",
            "message": "Document looks real but not present in registry",
            "ai_analysis": ai_result
        }), 200

    except ConnectionError as e:
        return jsonify({
            "error": "Blockchain connection failed",
            "detail": str(e)
        }), 503

    except Exception as e:
        return jsonify({
            "error": "Internal server error",
            "detail": str(e)
        }), 500

    finally:
        cleanup_files([path])


# ---------------- CHATBOT ROUTE ----------------
@app.route("/chat", methods=["POST"])
def chat():
    from chatbot_service import ask_gemini

    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "No message provided"}), 400

    user_message = data["message"]
    chat_history = data.get("history", [])

    result = ask_gemini(user_message, chat_history)
    return jsonify(result), 200


# ---------------- HEALTH CHECK ----------------
@app.route("/")
def home():
    return jsonify({"status": "Backend running"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5050)