import os
import sys
import argparse
from config import OPENAI_API_KEY, DEBUG_MODE
from memory import StatelessRedisMemory
from persona import get_persona_prompt, generate_dynamic_persona
from extraction import analyze_transcript
from classifier import classify_message
from utils import calculate_typing_delay, humanize_text
import time

def text_based_loop(persona_name="ramesh_uncle"):
    """
    Simulates the agent loop via text input for testing/verification.
    """
    print(f"--- Chakravyuh Agent (Persona: {persona_name}) ---")
    
    # Dynamic Persona Generation
    first_input = input("\nUser (Scammer): ")
    
    persona_choice = persona_name # Aligning with the instruction's variable name
    if persona_choice == "dynamic":
        print("[SETUP] Generating adaptive persona based on your message...")
        # In a real app, we'd pass the classified scam type here.
        # We assume general scam type for CLI or infer it? Let's just pass "General" and letting message drive it.
        persona_obj = generate_dynamic_persona(scam_type="General", incoming_message=first_input)
        print(f"[PERSONA] Generated: {persona_obj.name}, {persona_obj.age}y ({persona_obj.profession}) from {persona_obj.city}")
        system_prompt = persona_obj.system_prompt
        persona_label = persona_obj.name.split()[0]
    elif persona_choice == "vicky":
        # This block was incomplete in the instruction. Assuming it's meant to set persona_label.
        # For now, we'll use the default persona logic if 'vicky' is chosen and not dynamic.
        system_prompt = get_persona_prompt(persona_name)
        persona_label = persona_name # Or some specific label for 'vicky'
    else:
        system_prompt = get_persona_prompt(persona_name)
        persona_label = persona_name

    print("Initializing memory...")
    session_id = "test_session_1"
    # Using default local redis if available, else standard dict memory will be used inside LangChain but persistence fails if Redis not up.
    # We'll assume Redis might not be up for this simple test and handle it?
    # Actually StatelessRedisMemory tries to connect. If it fails, it might error.
    
    try:
        memory = StatelessRedisMemory(session_id=session_id)
        # Pre-load context
        context = memory.load_context()
    except Exception as e:
        print(f"Warning: Redis connection failed ({e}). Proceeding with in-memory session only.")
        memory = None

    # Get System Prompt
    # System prompt is already set above
    # print(f"DEBUG System Prompt Head: {system_prompt[:500]}...")

    # We need to process the first input that was already typed
    user_input = first_input
    
    while True:
        # Loop body (extraction, response, etc.)
        # ... logic needs to move inside loop or we call it once before loop?
        # Actually, main.py structure currently has extraction inside loop. 
        if not is_first_turn:
            user_input = input("\nUser (Scammer): ")
        
        is_first_turn = False
        
        if user_input.lower() in ["exit", "quit"]:
            break
            
        # 0. Classification (Filtering)
        # Check if it's a scam before engaging deeply? or check if NOT a scam to terminate?
        # User requirement: "detect whether this particular message is a scam or not"
        classification = classify_message(user_input)
        print(f"[CLASSIFIER] Scam: {classification.is_scam} ({classification.confidence*100:.1f}%) - {classification.reason}")
        
        # Optionally, we could exit if it's NOT a scam to avoid harassing innocent people.
        # if not classification.is_scam and classification.confidence > 0.8:
        #    print("Agent: This doesn't look like a scam. Hanging up.")
        #    break
        
        # 1. Extraction (Async in real world)
        intel = analyze_transcript(user_input)
        if intel.extracted_upi_ids:
            print(f"[INTEL] Detected UPI: {intel.extracted_upi_ids}")

        # 2. Agent Response
        # Construct full prompt
        # In a real app, we'd use LangChain's chains. Here simplified for the loop:
        from langchain.schema import HumanMessage, SystemMessage
        
        # Current history from memory + new input
        messages = [SystemMessage(content=system_prompt)]
        if memory:
            messages.extend(memory.memory.chat_memory.messages)
        
        messages.append(HumanMessage(content=user_input))
        
        # Call LLM
        try:
            if memory:
                response = memory.llm.invoke(messages)
            else:
                # Fallback if memory init failed
                from langchain_openai import ChatOpenAI
                llm = ChatOpenAI(temperature=0.7, openai_api_key=OPENAI_API_KEY)
                response = llm.invoke(messages)
            
            ai_text = response.content
            
            # 2a. Realism (Delay & Humanization)
            # Calculate delay
            delay = calculate_typing_delay(ai_text, persona_speed_factor=1.2 if persona_name=="ramesh_uncle" else 0.8)
            print(f"[REALISM] Typing delay: {delay:.2f}s...")
            time.sleep(delay)
            
            # Humanize text
            final_text = humanize_text(ai_text)
            print(f"\nAgent ({persona_label}): {final_text}")
            # print(f"(Original: {ai_text})")

            # 3. Save Context
            if memory:
                memory.save_context(user_input, ai_text)

        except Exception as e:
            print(f"LLM Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chakravyuh Agent Runner")
    parser.add_argument("--mode", type=str, default="text", choices=["text", "voice"], help="Interaction mode")
    parser.add_argument("--persona", type=str, default="ramesh_uncle", help="Persona to adopt")
    
    args = parser.parse_args()
    
    if args.mode == "text":
        text_based_loop(args.persona)
    else:
        print("Voice mode requires Telephony integration (Twilio/Exotel). Please configure config.py and run logic.")
