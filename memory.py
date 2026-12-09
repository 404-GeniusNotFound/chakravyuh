from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import redis
import json
import os
from config import GROQ_API_KEY, REDIS_HOST, REDIS_PORT, REDIS_DB, DEBUG_MODE, GROQ_CHAT_MODEL

# Global fallback for local testing without Redis
_LOCAL_MEMORY_STORE = {}

class SimpleChatMemory:
    """Mock for langchain.memory.chat_memory to avoid dependency hell"""
    def __init__(self):
        self.messages = []

class SimpleBufferMemory:
    """Replacement for ConversationBufferMemory"""
    def __init__(self, memory_key="chat_history", return_messages=True):
        self.memory_key = memory_key
        self.chat_memory = SimpleChatMemory()

    def load_memory_variables(self, inputs):
        return {self.memory_key: self.chat_memory.messages}

    def save_context(self, inputs, outputs):
        pass

class StatelessRedisMemory:
    def __init__(self, session_id: str, redis_client: redis.Redis = None):
        self.session_id = session_id
        if redis_client:
            self.redis = redis_client
        else:
            self.redis = None
            try:
                r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)
                r.ping() 
                self.redis = r 
                if DEBUG_MODE:
                    print(f"Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")
            except Exception as e:
                self.redis = None
        
        self.llm = ChatGroq(
            temperature=0, 
            model=GROQ_CHAT_MODEL, 
            groq_api_key=GROQ_API_KEY
        )
        
        # Initialize Memory (Simple Version)
        self.memory = SimpleBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )

    def load_context(self):
        """
        Retrieves the serialized memory state from Redis or Local Store.
        """
        state = None
        try:
            if self.redis:
                raw_data = self.redis.get(f"session:{self.session_id}")
                if raw_data:
                    state = json.loads(raw_data)
            else:
                # Fallback
                state = _LOCAL_MEMORY_STORE.get(self.session_id)
                
            if state:
                # Reconstruct the message history
                messages = []
                for m in state.get('messages', []):
                    if m['type'] == 'human':
                        messages.append(HumanMessage(content=m['content']))
                    elif m['type'] == 'ai':
                        messages.append(AIMessage(content=m['content']))
                    elif m['type'] == 'system':
                        messages.append(SystemMessage(content=m['content']))
                
                self.memory.chat_memory.messages = messages
                if DEBUG_MODE:
                    print(f"Loaded context for session {self.session_id} ({len(messages)} msgs).")
            else:
                if DEBUG_MODE:
                    print(f"No context for {self.session_id}. New session.")
                    
        except Exception as e:
            print(f"Error loading context: {e}")
            pass
            
        return self.memory.load_memory_variables({})

    def save_context(self, user_input: str, ai_output: str):
        """
        Persists the updated state back to Redis or Local Store.
        """
        self.memory.save_context({"input": user_input}, {"output": ai_output})
        
        # Serialize the state
        messages_serialized = []
        for m in self.memory.chat_memory.messages:
            msg_type = "human"
            if isinstance(m, HumanMessage):
                msg_type = "human"
            elif isinstance(m, AIMessage):
                msg_type = "ai"
            elif isinstance(m, SystemMessage):
                msg_type = "system"
            
            messages_serialized.append({"type": msg_type, "content": m.content})
        
        state = {
            "messages": messages_serialized
        }
        
        try:
            if self.redis:
                self.redis.setex(f"session:{self.session_id}", 3600, json.dumps(state))
            else:
                _LOCAL_MEMORY_STORE[self.session_id] = state
                
            if DEBUG_MODE:
                print(f"Saved context for session {self.session_id}.")
        except Exception as e:
            print(f"Error saving context: {e}")
