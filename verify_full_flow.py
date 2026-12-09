import requests
import time
import json

BASE_URL = "http://127.0.0.1:8000"
import os
API_KEY = os.environ["CHAKRAVYUH_API_KEY"]
SESSION_ID = f"test-session-{int(time.time())}"

messages = [
    "Hello, I am calling from Paytm KYC department.",
    "Sir, your account is blocked.",
    "You need to verify your PAN card immediately.",
    "Please tell me your OTP.",
    "If you don't share, police will come.",
    "Why are you wasting my time? Give number."
]

print(f"--- Starting Simulation for Session: {SESSION_ID} ---")

for i, text in enumerate(messages):
    print(f"\n[Turn {i+1}] Sending: {text}")
    
    payload = {
        "sessionId": SESSION_ID,
        "message": {
            "sender": "scammer",
            "text": text,
            "timestamp": "2026-02-01T12:00:00Z"
        }
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/",
            json=payload,
            headers={"x-api-key": API_KEY, "Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Agent Reply: {data['reply']}")
            if data['status'] == 'error':
                 print(f"Error from API: {data}")
        else:
            print(f"HTTP Error: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"Request Failed: {e}")
        
    time.sleep(1)

print("\n--- Simulation Complete ---")
print("Check the Uvicorn logs. You should see '[CALLBACK] Sending payload...' after the 6th message.")
