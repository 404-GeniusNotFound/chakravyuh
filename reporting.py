import requests
import json
from config import GUVI_CALLBACK_URL

def report_to_guvi(session_id: str, scam_detected: bool, message_count: int, intel: dict, notes: str):
    """
    Sends the final execution result to the GUVI Hackathon Endpoint.
    """
    payload = {
        "sessionId": session_id,
        "scamDetected": scam_detected,
        "totalMessagesExchanged": message_count,
        "extractedIntelligence": {
            "bankAccounts": intel.get("extracted_bank_accounts", []),
            "upiIds": intel.get("extracted_upi_ids", []),
            "phishingLinks": [], # Add logic to extract links if needed
            "phoneNumbers": intel.get("extracted_phone_numbers", []),
            "suspiciousKeywords": [intel.get("scam_category", "General")] 
        },
        "agentNotes": notes
    }

    try:
        # Log the payload for debugging/user verification
        print(f"\n🚀 Sending Report to GUVI:\n{json.dumps(payload, indent=2)}")
        
        response = requests.post(GUVI_CALLBACK_URL, json=payload, timeout=5)
        if response.status_code == 200:
            print(f"✅ GUVI Callback Success (Server Reply): {response.text}")
        else:
            print(f"❌ GUVI Callback Failed ({response.status_code}): {response.text}")
    except Exception as e:
        print(f"❌ GUVI Callback Error: {e}")
