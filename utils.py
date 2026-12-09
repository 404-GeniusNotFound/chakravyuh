import time
import random
import re

def calculate_typing_delay(text: str, persona_speed_factor: float = 1.0) -> float:
    """
    Calculates a realistic typing delay.
    
    Args:
        text: The response text.
        persona_speed_factor: Multiplier. >1.0 for slower (older people), <1.0 for faster (youth).
    
    Returns:
        Delay in seconds.
    """
    words = len(text.split())
    # Average typing speed: 40 WPM -> ~0.67 words per second.
    # But for a phone/chat, maybe slower. Let's say 30 WPM -> 0.5 words/sec.
    # Base delay: 2 seconds (reading time) + 2 seconds per word? No that's too slow.
    # 0.5 seconds per word is reasonable for "generation" + "typing".
    
    # User request: 20 words -> 1-2 minutes.
    # That is ~3 to 6 seconds per word.
    
    # 2 seconds base "reaction time" + 0.8 seconds per word typing time
    # Adjusted by persona_speed_factor (Higher = Slower)
    base_delay = 2.0 
    typing_time = words * 0.8 * persona_speed_factor
    
    # Random variance
    jitter = random.uniform(0.8, 1.2)
    
    return base_delay + (typing_time * jitter)

def inject_typos(text: str, error_rate: float) -> str:
    """
    Randomly injects typos to simulate human error.
    """
    if not text: return text
    
    chars = list(text)
    final_chars = []
    
    # Keyboard adjacency map (simplified for QWERTY)
    nearby_keys = {
        'a': 'qsxz', 'b': 'vghn', 'c': 'xdfv', 'd': 'serfc', 'e': 'wsdfr',
        'f': 'dcvgt', 'g': 'vfthy', 'h': 'gbnju', 'i': 'ujko', 'j': 'hnmki',
        'k': 'jmlo', 'l': 'kop', 'm': 'njk', 'n': 'bhjm', 'o': 'iklp',
        'p': 'ol', 'q': 'wa', 'r': 'edft', 's': 'wadzx', 't': 'rfgy',
        'u': 'yhji', 'v': 'cgfb', 'w': 'qase', 'x': 'zsdc', 'y': 'tghu',
        'z': 'asx'
    }

    for char in chars:
        if random.random() < error_rate:
            if char.lower() in nearby_keys and random.random() < 0.5:
                 # Fat finger
                 final_chars.append(random.choice(nearby_keys[char.lower()]))
            else:
                 # Miss key or just skip
                 pass 
        else:
            final_chars.append(char)
            
    return "".join(final_chars)

def humanize_text(text: str, typo_rate: float = 0.0, use_emojis: bool = False, fluent_punctuation: bool = False) -> str:
    """
    Makes text look less robotic based on persona traits.
    """
    # Lowercase? Maybe usually true for SMS unless formal.
    # We'll make it random mix if fluent, but mostly lowercase for others.
    if not fluent_punctuation:
        text = text.lower()
    
    # Remove most punctuation if not fluent
    if not fluent_punctuation:
        text = re.sub(r'[^\w\s@.]', '', text)
    
    # Inject Typos
    text = inject_typos(text, error_rate=typo_rate)
    
    # Add random emoji if applicable (Very basic implementation)
    if use_emojis and random.random() < 0.3:
        emojis = ["🙏", "👍", "🤔", "😊", "😥"]
        text += " " + random.choice(emojis)

    return text.strip()
