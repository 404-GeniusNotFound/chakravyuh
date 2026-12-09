from fastapi import FastAPI, Header, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Union
import uvicorn
import os
import hmac
from dotenv import load_dotenv

from agent_engine import ChakravyuhAgent
from reporting import report_to_guvi
from extraction import ScammerIntel

load_dotenv()

app = FastAPI(title="Chakravyuh Agentic Honey-Pot API")

# CORS: no wildcard by default. Set CORS_ORIGINS="https://a.example,https://b.example" to allow browsers.
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()],
    allow_credentials=False,
    allow_methods=["POST"],
    allow_headers=["content-type", "x-api-key"],
)

# --- Models ---
class MessageContent(BaseModel):
    sender: str
    text: str
    timestamp: Union[str, int, float]

class WebhookPayload(BaseModel):
    sessionId: str
    message: MessageContent
    conversationHistory: Optional[List[MessageContent]] = []
    metadata: Optional[dict] = {}

class APIResponse(BaseModel):
    status: str
    reply: str

# --- Dependency ---
# In a real app, use dependency injection. Here global is fine for one agent.
agent = ChakravyuhAgent()

# --- Auth ---
# Fails closed: the server will not start without a key of its own.
API_KEY_SECRET = os.getenv("CHAKRAVYUH_API_KEY", "")
if len(API_KEY_SECRET) < 16:
    raise RuntimeError("Set CHAKRAVYUH_API_KEY to a random value of at least 16 characters.")

MAX_TEXT_CHARS = 4000        # longest message we will pass to the model
MAX_SESSIONS = 5000          # cap on in-memory sessions, so a flood cannot exhaust memory

# --- Stats Store (Simple in-memory for callback trigger) ---
# We need to accumulate intel across the session to send one final report.
# Ideally use Redis.
session_intel_store = {} 

"""@app.api_route("/", methods=["GET", "HEAD"])
async def root():
    return {"status": "online", "message": "Chakravyuh Honey-Pot is Active. Use POST / to interact."}

@app.api_route("/chat", methods=["GET", "HEAD"])
async def chat_get():
    return {"status": "online", "message": "Endpoint moved to root /. Please interact there."}"""

@app.post("/", response_model=APIResponse)
async def chat_endpoint(
    request: Request,
    background_tasks: BackgroundTasks,
    x_api_key: str = Header(None)
):
    # 1. Auth first, before reading the body. Constant-time comparison.
    if not x_api_key or not hmac.compare_digest(x_api_key.encode(), API_KEY_SECRET.encode()):
        raise HTTPException(status_code=401, detail="Invalid API Key")

    try:
        raw_body = await request.json()
        if not isinstance(raw_body, dict):
            raise ValueError("body must be a JSON object")
    except Exception:
        return APIResponse(status="error", reply="Invalid JSON body.")

    try:
        # 2. Extract Data (Flexible Parsing)
        # Handle "sessionId" vs "session_id", "message" vs "user_input"
        session_id = raw_body.get("sessionId") or raw_body.get("session_id") or "default-session"
        
        # Try getting text from nested 'message.text' OR flat 'text' OR 'input'
        user_text = ""
        if "message" in raw_body and isinstance(raw_body["message"], dict):
            user_text = raw_body["message"].get("text", "")
        elif "text" in raw_body:
            user_text = raw_body["text"]
        elif "input" in raw_body:
            user_text = raw_body["input"]
            
        if not isinstance(user_text, str) or not user_text:
             # Fallback for empty/check request
             user_text = "Hello"
        user_text = user_text[:MAX_TEXT_CHARS]
        session_id = str(session_id)[:128]
        
        # 2. Process Message
        result = agent.process_message(session_id, user_text)
        
        if result.get("status") == "error":
             return APIResponse(status="error", reply=result.get("reply", "System Error"))

        # 3. Aggregate Intelligence (Naive approach)
        if session_id not in session_intel_store:
            if len(session_intel_store) >= MAX_SESSIONS:
                session_intel_store.pop(next(iter(session_intel_store)))
            session_intel_store[session_id] = {
                "intel": ScammerIntel(extracted_phone_numbers=[], extracted_upi_ids=[], extracted_bank_accounts=[], scam_category="Unknown", urgency_score=1),
                "scam_detected": False,
                "turns": 0
            }
        
        # Update store
        current_intel = result.get("intelligence") # ScammerIntel object or None
        store = session_intel_store[session_id]
        
        if current_intel and isinstance(current_intel, ScammerIntel):
            # Merge lists
            store["intel"].extracted_phone_numbers.extend(current_intel.extracted_phone_numbers)
            store["intel"].extracted_upi_ids.extend(current_intel.extracted_upi_ids)
            store["intel"].extracted_bank_accounts.extend(current_intel.extracted_bank_accounts)
            
            # Dedup
            store["intel"].extracted_phone_numbers = list(set(store["intel"].extracted_phone_numbers))
            store["intel"].extracted_upi_ids = list(set(store["intel"].extracted_upi_ids))
            store["intel"].extracted_bank_accounts = list(set(store["intel"].extracted_bank_accounts))
        
        if result["scam_detected"]:
            store["scam_detected"] = True
            
        store["turns"] += 1
        
        # 4. Trigger Async Extraction (Fire and Forget)
        background_tasks.add_task(
            agent.extract_intelligence_async,
            session_id=session_id,
            user_input=user_text
        )

        return APIResponse(
            status="success",
            reply=result["reply"]
        )

    except HTTPException:
        raise
    except Exception as e:
        import logging
        logging.getLogger("chakravyuh").exception("handler error")
        return APIResponse(status="error", reply="Server error.")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
