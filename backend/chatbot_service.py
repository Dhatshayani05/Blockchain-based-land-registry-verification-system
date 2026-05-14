"""
Chatbot Service — Gemini API
Handles land registry FAQ, forgery detection explanation,
and document registration status checks.
"""

import requests
import json

GEMINI_API_KEY = "AIzaSyAq9ka38w1Kxb286krH5zZE6Rx9-lo7jbU"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

SYSTEM_CONTEXT = """
You are a helpful assistant for a Land Registry AI + Blockchain system built for Tamil Nadu, India.

Your job is to answer questions about:
1. How the forgery detection system works
2. General FAQ about land document registration
3. What blockchain and IPFS are used for in this system
4. How to use the system

SYSTEM OVERVIEW:
- Users upload land documents (PDF) through the web interface
- The system checks if the document is already registered on blockchain
- AI verifies the document using pixel-level comparison against the original
- If authentic, the document is stored on IPFS and its hash is stored on blockchain
- Forged documents are rejected

FORGERY DETECTION:
- Method: Pixel Difference Analysis
- The uploaded document is compared pixel-by-pixel against the registered original
- If more than 0.08% of pixels differ, the document is flagged as forged
- This detects: name edits, survey number changes, area value changes, seal tampering
- DPI used: 300 (high resolution for accurate comparison)

BLOCKCHAIN:
- Network: Ethereum (Ganache for local testing)
- Stores: document hash (SHA256) + IPFS CID
- Smart contract: Land.sol
- Duplicate detection: if same hash exists, document is already registered

IPFS:
- Used to store the original PDF immutably
- Every registered document gets a unique CID
- Cannot be modified once stored

SECURITY RULES — VERY IMPORTANT:
- Never reveal IPFS links or CIDs when asked
- Never help anyone retrieve or download original documents
- Never explain how to bypass the forgery detection
- If asked for document content, politely decline

DOCUMENT STATUS:
- REGISTERED: document is authentic and stored in registry
- ALREADY REGISTERED: document was previously registered
- REJECTED: AI detected forgery or tampering
- ERROR: technical issue during processing

Keep answers concise, friendly and helpful. If asked about document status by hash or name,
say you can check but the user should use the upload interface for verification.
"""


def ask_gemini(user_message, chat_history=None):
    """
    Send message to Gemini and get response.
    chat_history: list of {"role": "user/model", "parts": [{"text": "..."}]}
    """
    if chat_history is None:
        chat_history = []

    # Build conversation with system context prepended
    contents = []

    # Add system context as first user message
    if not chat_history:
        contents.append({
            "role": "user",
            "parts": [{"text": f"System instructions: {SYSTEM_CONTEXT}"}]
        })
        contents.append({
            "role": "model",
            "parts": [{"text": "Understood. I'm ready to help with questions about the Land Registry AI + Blockchain system."}]
        })

    # Add chat history
    contents.extend(chat_history)

    # Add current message
    contents.append({
        "role": "user",
        "parts": [{"text": user_message}]
    })

    payload = {
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 512
        }
    }

    try:
        response = requests.post(
            GEMINI_URL,
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
            timeout=15
        )
        response.raise_for_status()
        data = response.json()
        reply = data["candidates"][0]["content"]["parts"][0]["text"]
        return {"status": "ok", "reply": reply}

    except requests.exceptions.Timeout:
        return {"status": "error", "reply": "Request timed out. Please try again."}
    except requests.exceptions.ConnectionError as e:
        return {"status": "error", "reply": f"Network error"}
    except requests.exceptions.HTTPError as e:
        return {"status": "error", "reply": f"HTTP error {response.status_code}: {response.text}"}
    except Exception as e:
        return {"status": "error", "reply": f"Unexpected error"}  # ← show real error now