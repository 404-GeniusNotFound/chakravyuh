from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from config import GROQ_API_KEY, GROQ_CHAT_MODEL

class ScamClassification(BaseModel):
    is_scam: bool = Field(..., description="True if the message is likely a scam attempt, False otherwise.")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score between 0 and 1.")
    reason: str = Field(..., description="Brief reason for the classification.")
    scam_type: str = Field("Unknown", description="Type of scam (e.g., 'KYC', 'Lottery', 'Job') if applicable.")

def classify_message(text: str) -> ScamClassification:
    """
    Analyzes the incoming text to determine if it's a scam.
    """
    if not GROQ_API_KEY:
        return ScamClassification(is_scam=True, confidence=0.0, reason="No API Key", scam_type="System Error")

    try:
        llm = ChatGroq(
            model=GROQ_CHAT_MODEL,
            groq_api_key=GROQ_API_KEY,
            temperature=0
        )
        structured_llm = llm.with_structured_output(ScamClassification)
        
        prompt = f"""
        You are a cyber-security analyst.
        Analyze the following message and determine if it is a scam attempt typical of Indian UPI fraud (KYC, Lottery, Sextortion, etc.).
        
        Message: "{text}"
        """
        
        return structured_llm.invoke(prompt)

    except Exception as e:
        print(f"Classification Error: {e}")
        return ScamClassification(is_scam=False, confidence=0.0, reason="Error", scam_type="Error")
