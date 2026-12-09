import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# Groq Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_CHAT_MODEL = "llama-3.1-8b-instant"
GROQ_EXTRACTION_MODEL = "llama-3.3-70b-versatile"

# Redis Configuration (for State Management)
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))

# GUVI Hackathon Configuration
GUVI_CALLBACK_URL = "https://hackathon.guvi.in/api/updateHoneyPotFinalResult"

# Telephony Configuration (Twilio/Exotel Stub)
TELEPHONY_PROVIDER = os.getenv("TELEPHONY_PROVIDER", "twilio")
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

# Voice Synthesis (ElevenLabs/Sarvam)
XI_API_KEY = os.getenv("XI_API_KEY")

# Application Settings
DEBUG_MODE = os.getenv("DEBUG_MODE", "False").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

if __name__ == "__main__":
    print(f"Loaded Config: DEBUG={DEBUG_MODE}, REDIS={REDIS_HOST}:{REDIS_PORT}")
