import requests
import uuid
import sys

# Configuration
API_URL = "http://127.0.0.1:8000/"
import os
API_KEY = os.environ["CHAKRAVYUH_API_KEY"]
SESSION_ID = f"interactive-test-{uuid.uuid4().hex[:8]}"

def chat_loop():
    print(f"\n--- Chakravyuh API Tester (Session: {SESSION_ID}) ---")
    print("Type your message. Press [Enter] twice to send. Type 'exit' to quit.\n")
    print(f"Connecting to: {API_URL}")
    print("-" * 50)
    
    while True:
        try:
            print("\nYou (Scammer) [Press Enter twice to send]:")
            lines = []
            while True:
                try:
                    line = input(">> ")
                except EOFError:
                    break # Handle Ctrl+D
                    
                if not line.strip() and not lines:
                    # Empty first line, maybe just stray enter
                    continue
                
                if not line and lines:
                    # Empty line AFTER content -> Send
                    break
                
                if line.strip():
                    lines.append(line)
            
            user_input = "\n".join(lines)
            
            if not user_input.strip():
                continue

            if user_input.lower().strip() in ["exit", "quit"]:
                print("Exiting...")
                break

            # Construct Payload
            payload = {
                "sessionId": SESSION_ID,
                "message": {
                    "sender": "scammer",
                    "text": user_input,
                    "timestamp": "2026-02-01T12:00:00Z"
                }
            }

            # Send Request
            try:
                print("...", end="", flush=True)
                response = requests.post(
                    API_URL,
                    json=payload,
                    headers={"x-api-key": API_KEY},
                    timeout=30
                )
                print("\r", end="") # Clear loading dots
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "success":
                        reply = data.get("reply", "<No Reply>")
                        delay = data.get("delay_seconds", 0)
                        
                        if delay > 0:
                            print(f"\r[Victim is typing... ({delay:.1f}s)]", end="", flush=True)
                            time.sleep(delay)
                            print("\r" + " " * 40 + "\r", end="") # Clear typing line
                            
                        print(f"Agent: {reply}")
                    else:
                        print(f"[API Error]: {data}")
                else:
                    print(f"[HTTP Error {response.status_code}]: {response.text}")

            except requests.exceptions.ConnectionError:
                print("\r[Error]: Could not connect to API. Is 'uvicorn api:app' running?")
            except Exception as e:
                print(f"\r[Error]: {e}")

        except KeyboardInterrupt:
            print("\nExiting...")
            break

if __name__ == "__main__":
    chat_loop()
