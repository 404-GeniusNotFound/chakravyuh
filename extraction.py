from langchain_groq import ChatGroq
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
import re
from config import GROQ_API_KEY, GROQ_EXTRACTION_MODEL

class ScammerIntel(BaseModel):
    """Schema for extracting scammer details from conversation transcripts."""
    scam_category: str = Field(..., description="Type of scam: KYC, Electricity, Lottery, Sextortion, etc.")
    extracted_upi_ids: List[str] = Field(default_factory=list, description="Any UPI IDs mentioned for payment.")
    extracted_phone_numbers: List[str] = Field(default_factory=list, description="Indian mobile numbers mentioned.")
    extracted_bank_accounts: List[str] = Field(default_factory=list, description="Bank account numbers mentioned.")
    mule_account_name: Optional[str] = Field(None, description="The name the scammer asks to verify (e.g., 'Rahul Enterprises').")
    urgency_score: int | str = Field(..., description="Rating of how much pressure the scammer is applying (1-10).")

    @field_validator('urgency_score', mode='before')
    def parse_urgency(cls, v):
        try:
            return int(v)
        except:
            return 1

    @field_validator('extracted_upi_ids')
    def validate_upi_format(cls, v):
        """Validates that extracted strings look like valid UPI IDs."""
        valid_ids = []
        # Regex for standard UPI VPA format
        upi_pattern = re.compile(r"^[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z]{2,64}$")
        for upi in v:
            clean_upi = upi.strip().lower()
            if upi_pattern.match(clean_upi):
                valid_ids.append(clean_upi)
        return valid_ids

def analyze_transcript(transcript_segment: str) -> ScammerIntel:
    """
    Invokes the LLM to extract structured data from the raw transcript.
    """
    if not GROQ_API_KEY:
        return ScammerIntel(scam_category="Unknown", urgency_score=1)

    try:
        llm = ChatGroq(
            model=GROQ_EXTRACTION_MODEL,
            groq_api_key=GROQ_API_KEY,
            temperature=0
        )
        structured_llm = llm.with_structured_output(ScammerIntel)
        
        prompt = f"""
        You are a forensic analyst.
        Extract intelligence from the following scam call transcript.
        
        Transcript: "{transcript_segment}"
        """
        
        return structured_llm.invoke(prompt)

    except Exception as e:
        print(f"Extraction Error: {e}")
        return ScammerIntel(scam_category="Error", urgency_score=1)
