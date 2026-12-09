from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from config import GROQ_API_KEY, GROQ_EXTRACTION_MODEL

class PersonaProfile(BaseModel):
    name: str = Field(..., description="Full Indian name.")
    age: int = Field(..., description="Age between 20 and 70.")
    city: str = Field(..., description="An Indian city.")
    profession: str = Field(..., description="Job or background (e.g., Student, Housewife, Shopkeeper).")
    vulnerability: str = Field(..., description="Psychological weakness (e.g., Greed, Fear of Authority, Loneliness).")
    linguistic_style: str = Field(..., description="Speaking style (e.g., Rough Hinglish, Excessive Politeness, Confused).")
    
    # New Typing Characteristics
    typing_speed: float = Field(..., description="Multiplier for typing delay. 0.8 (Fast/Young) to 2.5 (Slow/Old).")
    typo_rate: float = Field(..., description="Probability of typo per character. 0.0 (Perfect) to 0.15 (Messy).")
    use_emojis: bool = Field(..., description="If True, occasionally adds emojis.")
    fluent_punctuation: bool = Field(..., description="If False, strips most punctuation (SMS style).")
    
    system_prompt: str = Field(..., description="The full system prompt for this persona.")

# Generic Default Fallback (Only used if LLM generation fails)
DEFAULT_FALLBACK_PROMPT = """
You are an average Indian citizen.
CONTEXT: You received a suspicious message.
GOAL: Waste time. Be confused.
STYLE: Short SMS, broken English, no punctuation.
"""

def generate_dynamic_persona(scam_type: str = "General", incoming_message: str = "") -> PersonaProfile:
    """
    Generates a unique persona based on the specific scam context.
    """
    if not GROQ_API_KEY:
         # Emergency Fallback
         return PersonaProfile(
            name="Default User", age=40, city="Mumbai", profession="Office Worker", 
            vulnerability="Confused", linguistic_style="Neutral", 
            typing_speed=1.5, typo_rate=0.05, use_emojis=False, fluent_punctuation=False,
            system_prompt=DEFAULT_FALLBACK_PROMPT
        )

    try:
        structured_llm = ChatGroq(
            temperature=1.0, 
            model=GROQ_EXTRACTION_MODEL,
            groq_api_key=GROQ_API_KEY
        ).with_structured_output(PersonaProfile)

        prompt = f"""
        You are an expert Deception Engineer.
        Analyze the following SCAM MESSAGE received by a potential victim:
        "{incoming_message}"
        
        Create a HIGHLY DETAILED Indian persona (victim) most likely to receive this.
        Write a `system_prompt` for an AI agent to roleplay this person to WASTE the scammer's time.
        
        CRITICAL RULES FOR THE AGENT:
        1. REPLY LENGTH: VERY SHORT (Max 1 sentence or 10 words). It's an SMS/Chat.
        2. STYLE: Casual, slightly broken English/Hinglish.
        3. TYPING: Pretend to be typing on a phone (laziness, indifference).
        """
        
        return structured_llm.invoke(prompt)

    except Exception as e:
        print(f"Persona Generation Error: {e}")
        return PersonaProfile(
            name="Default User", age=40, city="Mumbai", profession="Office Worker", 
            vulnerability="Confused", linguistic_style="Neutral", 
            typing_speed=1.5, typo_rate=0.05, use_emojis=False, fluent_punctuation=False,
            system_prompt=DEFAULT_FALLBACK_PROMPT
        )

def get_persona_prompt(persona_name_or_obj):
    if isinstance(persona_name_or_obj, PersonaProfile):
        return persona_name_or_obj.system_prompt
    return DEFAULT_FALLBACK_PROMPT
